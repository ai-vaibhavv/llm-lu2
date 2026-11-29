import json
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from itertools import islice
from pathlib import Path
from time import perf_counter
from zoneinfo import ZoneInfo

import torch
from peft import PeftConfig, PeftModel
from tqdm import tqdm
from transformers import AutoModelForCausalLM, AutoTokenizer

ANSWER_INSTRUCTION = "Provide a short explanation of your answer. Put your final numeric answer in \\boxed{...}."
ROOT = Path(__file__).resolve().parent
DEFAULT_BENCHMARK = ROOT / "data/test.txt"
MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"


def extract_answer(text):
    """Extract the final boxed answer, or accept a bare numeric response."""
    text = text.strip().removesuffix("<|im_end|>").strip()
    boxes = re.findall(r"\\boxed\{([^{}]*)\}", text)
    return boxes[-1].strip() if boxes else text


def numeric_answer(text):
    """Accept a final boxed number or a bare number, never numbers inside prose."""
    value = extract_answer(text)
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", value):
        return None
    try:
        number = Decimal(value)
        return number if number.is_finite() else None
    except InvalidOperation:
        return None


def _validate_settings(limit, max_new_tokens, batch_size):
    for name, value in (("max_new_tokens", max_new_tokens), ("batch_size", batch_size)):
        if type(value) is not int or value < 1:
            raise ValueError(f"{name} must be a positive integer.")
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("limit must be a positive integer or None.")


def _read_examples(benchmark, limit):
    with open(benchmark, encoding="utf-8") as file:
        for index, question in enumerate(islice(file, limit), start=1):
            answer = next(file, None)
            if answer is None or not question.strip() or not answer.strip():
                raise ValueError(f"Example {index}: expected a nonempty question/answer pair.")
            if numeric_answer(answer.strip()) is None:
                raise ValueError(f"Example {index}: ground truth must be a numeric answer.")
            yield question.strip(), answer.strip()


def _trim_completion(token_ids, eos_ids, pad_id):
    # Keep the first EOS for token accounting, but discard batch padding after it.
    for index, token_id in enumerate(token_ids):
        if token_id in eos_ids:
            return token_ids[:index + 1]
    while token_ids and token_ids[-1] == pad_id:
        token_ids.pop()
    return token_ids


@torch.inference_mode()
def evaluate(benchmark, model, tokenizer, limit=None, max_new_tokens=512,
             results_dir="results", generation_kwargs=None, seed=42, batch_size=1):
    """Return (accuracy [0–1], unpadded prompt + output tokens, seconds, correct, total).

    Save responses and percentage accuracy in JSON after every batch. Use identical
    prompts and generation settings for baseline and checkpoint evaluation. Greedy
    decoding is the default; sampling can depend on batch size even with a fixed seed.
    """
    _validate_settings(limit, max_new_tokens, batch_size)
    examples = list(_read_examples(benchmark, limit))
    if not examples:
        raise ValueError("The benchmark must contain at least one question/answer pair.")
    model.eval()
    tokenizer.padding_side = "left"
    if tokenizer.pad_token_id is None:
        if tokenizer.eos_token_id is None:
            raise ValueError("The tokenizer needs a padding token or EOS token for batching.")
        tokenizer.pad_token = tokenizer.eos_token
    generation_kwargs = {
        "do_sample": False, "num_beams": 1, "num_return_sequences": 1,
        "use_cache": True, "pad_token_id": tokenizer.pad_token_id,
        **(generation_kwargs or {}),
    }
    if generation_kwargs["num_return_sequences"] != 1:
        raise ValueError("Evaluation requires exactly one response per question.")
    if generation_kwargs.get("return_dict_in_generate"):
        raise ValueError("return_dict_in_generate must be False.")
    eos_ids = generation_kwargs.get("eos_token_id", model.generation_config.eos_token_id)
    if eos_ids is None:
        eos_ids = tokenizer.eos_token_id
    eos_ids = set(eos_ids if isinstance(eos_ids, (list, tuple)) else [eos_ids])
    torch.manual_seed(seed)
    directory = Path(results_dir)
    directory.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(ZoneInfo("Europe/Berlin")).strftime("%Y-%m-%d_%H%M%S_%f")
    output_path = directory / f"{timestamp}.json"
    metadata = {
        "model_name": model.config._name_or_path,
        "num_parameters": f"{sum(p.numel() for p in model.parameters())/1e6:.2f}M",
        "benchmark": str(benchmark),
        "max_new_tokens": max_new_tokens,
        "answer_format": "boxed",
        "generation_kwargs": generation_kwargs,
        "seed": seed,
        "batch_size": batch_size,
        "token_counting": "Prompt and generated tokens including EOS, excluding batch padding",
    }
    if model.device.type == "cuda":
        torch.cuda.synchronize(model.device)
    start = perf_counter()
    correct = tokens = count = 0
    with open(output_path, "x", encoding="utf-8") as results, tqdm(
        total=len(examples), desc="Evaluating", unit="question", dynamic_ncols=True,
    ) as progress:
        # Append rows without rewriting previous responses; refresh the JSON footer.
        results.write(json.dumps(metadata, ensure_ascii=False, indent=2)[:-2] + ',\n  "responses": [\n')
        position = results.tell()
        results.write('  ],\n  "summary": ' + json.dumps({
            "accuracy": 0.0, "correct": 0, "total": 0, "total_tokens": 0, "seconds": 0.0,
        }) + '\n}')
        results.flush()
        for offset in range(0, len(examples), batch_size):
            batch = examples[offset:offset + batch_size]
            messages = [
                [{"role": "user", "content": question + "\n" + ANSWER_INSTRUCTION}]
                for question, _ in batch
            ]
            inputs = tokenizer.apply_chat_template(
                messages, tokenize=True, add_generation_prompt=True,
                return_dict=True, return_tensors="pt", padding=True,
            ).to(model.device)
            output = model.generate(**inputs, max_new_tokens=max_new_tokens, **generation_kwargs)
            # Decoder-only generation returns the entire padded prompt before the completion.
            new_tokens = output[:, inputs["input_ids"].shape[-1]:].tolist()
            new_tokens = [_trim_completion(ids, eos_ids, generation_kwargs["pad_token_id"])
                          for ids in new_tokens]
            responses = tokenizer.batch_decode(new_tokens, skip_special_tokens=False)
            decoded = tokenizer.batch_decode(new_tokens, skip_special_tokens=True)
            prompt_lengths = inputs["attention_mask"].sum(dim=1).tolist()
            results.seek(position)
            for index, (question, answer) in enumerate(batch):
                prediction = extract_answer(decoded[index])
                value, target = numeric_answer(prediction), numeric_answer(answer)
                matched = value is not None and target is not None and value == target
                if count:
                    results.write(",\n")
                json.dump({"question": question, "prediction": prediction,
                           "ground_truth": answer, "correct": matched,
                           "raw_response": responses[index],
                           "generated_tokens": len(new_tokens[index])}, results, ensure_ascii=False)
                correct += matched
                tokens += prompt_lengths[index] + len(new_tokens[index])
                count += 1
            position = results.tell()
            if model.device.type == "cuda":
                torch.cuda.synchronize(model.device)
            summary = {"accuracy": round(100 * correct / count, 2), "correct": correct, "total": count,
                       "total_tokens": tokens, "seconds": perf_counter() - start}
            results.write('\n  ],\n  "summary": ' + json.dumps(summary) + '\n}')
            results.truncate()
            results.flush()
            progress.update(len(batch))
            progress.set_postfix(correct=f"{correct}/{count}", accuracy=f"{correct / count:.0%}", refresh=False)
    print(f"Results saved to {output_path}")
    return correct / max(count, 1), tokens, perf_counter() - start, correct, count


def evaluate_checkpoint(checkpoint_path, benchmark=DEFAULT_BENCHMARK, *, limit=None,
                        max_new_tokens=512, results_dir=ROOT / "results", seed=42,
                        batch_size=1):
    """Load a checkpoint directory, save evaluation results, and return accuracy (0–1).

    Pass a checkpoint-N or final directory. Both LoRA adapters and full model
    checkpoints are supported. By default, evaluate every benchmark question.
    """
    checkpoint = Path(checkpoint_path).expanduser().resolve()
    if not checkpoint.is_dir():
        raise FileNotFoundError(f"Checkpoint directory not found: {checkpoint}")
    _validate_settings(limit, max_new_tokens, batch_size)
    benchmark = Path(benchmark).expanduser().resolve()
    if not benchmark.is_file():
        raise FileNotFoundError(f"Benchmark file not found: {benchmark}")

    adapter = (checkpoint / "adapter_config.json").is_file()
    model_source = (PeftConfig.from_pretrained(str(checkpoint)).base_model_name_or_path
                    if adapter else str(checkpoint))
    tokenizer_source = str(checkpoint) if (checkpoint / "tokenizer_config.json").is_file() else model_source
    tokenizer = AutoTokenizer.from_pretrained(tokenizer_source)
    model = AutoModelForCausalLM.from_pretrained(model_source, dtype="auto", device_map="auto")
    if adapter:
        model = PeftModel.from_pretrained(model, str(checkpoint))
    model.eval()
    # Record the evaluated checkpoint in the evaluator's JSON metadata.
    model.config._name_or_path = str(checkpoint)
    accuracy, tokens, seconds, correct, total = evaluate(
        benchmark, model, tokenizer, limit=limit, max_new_tokens=max_new_tokens,
        results_dir=results_dir, seed=seed, batch_size=batch_size,
    )
    print(f"Final accuracy: {accuracy:.2%} ({correct}/{total}), tokens: {tokens}, time: {seconds:.2f}s")
    return accuracy


if __name__ == "__main__":
    # Edit these settings directly; None evaluates the original pretrained model.
    checkpoint_path = None  # For example: ROOT / "checkpoints/my-run/checkpoint-100"
    evaluation_settings = {
        "benchmark": DEFAULT_BENCHMARK,
        "limit": None,
        "max_new_tokens": 512,
        "results_dir": ROOT / "results",
        "seed": 42,
        "batch_size": 4,  # Increase if GPU memory permits; but for your report.pdf use the default values because performance may vary with batchsize.
    }
    if checkpoint_path is None:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
        model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype="auto", device_map="auto")
        accuracy, tokens, seconds, correct, total = evaluate(
            model=model, tokenizer=tokenizer, **evaluation_settings,
        )
        print(f"Baseline accuracy: {accuracy:.2%} ({correct}/{total}), "
              f"tokens: {tokens}, time: {seconds:.2f}s")
    else:
        evaluate_checkpoint(checkpoint_path, **evaluation_settings)
