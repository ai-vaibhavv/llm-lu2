## Failure kinds

- correct: 79
- wrong_value: 15
- sign_error: 6

## Accuracy by decimal

| value | correct | total |
|---|---|---|
| False | 22 | 29 |
| True | 57 | 71 |

## Accuracy by negative

| value | correct | total |
|---|---|---|
| False | 13 | 17 |
| True | 66 | 83 |

## Accuracy by large

| value | correct | total |
|---|---|---|
| False | 29 | 36 |
| True | 50 | 64 |

## Accuracy by template

| value | correct | total |
|---|---|---|
| Add N and N. | 4 | 5 |
| Add together N and N. | 3 | 4 |
| Calculate N + N. | 4 | 5 |
| Calculate N - N. | 2 | 4 |
| N + N | 8 | 8 |
| N - N | 5 | 6 |
| N+N | 5 | 5 |
| Put together N and N. | 3 | 5 |
| Subtract N from N. | 6 | 6 |
| Sum N and N. | 5 | 5 |
| Total of N and N. | 3 | 5 |
| What is N + N? | 2 | 3 |
| What is N - N? | 10 | 10 |
| What is N less than N? | 2 | 4 |
| What is N minus N? | 2 | 3 |
| What is N plus N? | 2 | 3 |
| What is N take away N? | 5 | 5 |
| What is the difference between N and N? | 1 | 5 |
| What is the distance between N and N? | 1 | 1 |
| Work out N + N. | 2 | 3 |
| Work out N - N. | 4 | 5 |

## Before vs after

- fixed: 52
- broken: 3
- still_wrong: 18
- kept: 27

### fixed

- What is -22.19183 take away -2.91? | truth -19.28183 | before '20.28183' (wrong_value) | after '-19.28183' (correct)
- Total of 6899623 and -428.3. | truth 6899194.7 | before 'To find the total of 6899623 and -428.3, we simply add these two numbers together:\n\n\\[\n6899623 + (-428.3) = 6899194.7\n\\]\n\nTherefore, the sum is \\(6899194.7\\).' (no_box) | after '6899194.7' (correct)
- Subtract 3.857 from -153048. | truth -153051.857 | before '-153048.037' (wrong_value) | after '-153051.857' (correct)
- Work out 9245624 - -0.3. | truth 9245624.3 | before '9245627.3' (wrong_value) | after '9245624.3' (correct)
- -0.12395653181+-5 | truth -5.12395653181 | before 'The given expression is -0.12395653181 ± 5. This expression represents a range or interval that includes the value -0.12395653181 and extends to 5 units beyond it.\n\nTo break this down further:\n- The first part of the expression (-0.12395653181) indicates that we start with a negative number.\n- The second part (+5) means that the entire range goes up to 5 units above the starting point.\n\nSo, the range would be from -0.12395653181 to approximately 4.8760434682 (since adding 5 to -0.12395653181 gives us 4.8760434682).\n\nTherefore, the numeric answer for this expression is approximately **4.876**.' (no_box) | after '-5.12395653181' (correct)
- 0 + -34702.274 | truth -34702.274 | before 'The expression \\( 0 + (-34702.274) \\) results in the number \\(-34702.274\\). This is because adding zero to any number does not change its value; it remains unchanged. Therefore, the final result is simply the negative of the original number.' (no_box) | after '-34702.274' (correct)
- What is -2010 take away 41.6743? | truth -2051.6743 | before '-2014.6743' (wrong_value) | after '-2051.6743' (correct)
- 112973.3135 + 0.4 | truth 112973.7135 | before '112973.3135' (wrong_value) | after '112973.7135' (correct)
- Add -5 and -169.4852779. | truth -174.4852779 | before '-170' (wrong_value) | after '-174.4852779' (correct)
- What is 254 less than 9510872? | truth 9510618 | before '9510617' (wrong_value) | after '9510618' (correct)
- What is -2 minus -709.7387? | truth 707.7387 | before '-711.7387' (wrong_value) | after '707.7387' (correct)
- Add -194397 and -77. | truth -194474 | before '194300' (wrong_value) | after '-194474' (correct)
- Calculate -4.411416 - 3. | truth -7.411416 | before "To calculate \\(-4.411416 - 3\\), we can follow these steps:\n\n1. **Understand the problem**: We need to subtract 3 from \\(-4.411416\\).\n\n2. **Align the decimal points**: When adding or subtracting numbers with different number of decimal places, it's often easier to align them by their decimal points.\n\n   \\[\n   \\begin{array}{r}\n     -4.411416 \\\\\n   +3.000000 \\\\\n   \\hline\n   \\end{array}\n   \\]\n\n3. **Perform the subtraction**:\n   - Start from the rightmost digit (the hundredths place).\n   - Subtract \\(3\\) from \\(4\\), which gives \\(1\\).\n   - Write down \\(1\\).\n   - Move to the tenths place: \\(4 - 0 = 4\\).\n   - Write down \\(4\\).\n   - Move to the units place: \\(-4 - 3 = -7\\).\n   - Since we're dealing with negative numbers, we write down \\(-7\\) and carry over \\(1\\) to the tens place.\n   - Move to the tens place: \\(-4 - 3 = -7\\).\n   - Since we're dealing with negative numbers, we write down \\(-7\\) and carry over \\(1\\) to the hundreds place.\n   - Move to the hundreds place: \\(-4 - 3 = -7\\).\n   - Since we're dealing with negative numbers, we write down \\(-7\\) and carry over \\(1\\) to the thousands place.\n   - Move to the thousands place: \\(-4 - 3 = -7\\).\n   - Since we're dealing with negative numbers, we write down \\(-7\\) and carry over \\(1\\) to the ten-thousands place.\n   - Move to the ten-thousands place: \\(-4 - 3 = -7\\).\n   - Since we're dealing with negative numbers, we write down \\(-7\\) and carry over \\(1\\) to the hundred-thousands place.\n   - Move to the hundred-thousands place: \\(-4 - 3 = -7\\).\n   - Since we're dealing with negative numbers, we write down \\(-7\\) and carry over \\(1\\) to the million-thousands place.\n   - Move to the million-thousands place: \\(-4 - 3" (truncated) | after '-7.411416' (correct)
- Calculate 11377419714 + 0.1. | truth 11377419714.1 | before '11377419716.1' (wrong_value) | after '11377419714.1' (correct)
- Subtract 32277.0351 from -0.2. | truth -32277.2351 | before '-32277.0351' (wrong_value) | after '-32277.2351' (correct)
- Work out -5519914 + 5. | truth -5519909 | before '5519919' (wrong_value) | after '-5519909' (correct)
- Add together 115116.4 and 3.2. | truth 115119.6 | before '115116.42' (wrong_value) | after '115119.6' (correct)
- What is 0.0656 plus -70903? | truth -70902.9344 | before '70903.0656' (wrong_value) | after '-70902.9344' (correct)
- 0.0210944+772.99 | truth 773.0110944 | before '773.00' (wrong_value) | after '773.0110944' (correct)
- Sum 56 and 1073321. | truth 1073377 | before 'The sum of 56 and 1073321 is:\n\n\\[\n56 + 1073321 = 1073377\n\\]\n\nThis result can be verified using basic arithmetic operations or by converting the numbers to their decimal form.' (no_box) | after '1073377' (correct)
- -15452.3337 - -2 | truth -15450.3337 | before "The given numbers are -15452.3337 and -2. To provide a brief explanation:\n\n1. The first number is -15452.3337.\n   This represents a negative value because it's less than zero.\n\n2. The second number is -2.\n   This also represents a negative value because it's less than zero.\n\nWhen you add these two negative values together, the result will be:\n\\[\n-15452.3337 + (-2) = -15454.3337\n\\]\n\nSo, the sum of -15452.3337 and -2 is -15454.3337." (no_box) | after '-15450.3337' (correct)
- Work out 3 - -600620616. | truth 600620619 | before '-600620613' (wrong_value) | after '600620619' (correct)
- -8.47325 - -1.81 | truth -6.66325 | before '-8.47325' (wrong_value) | after '-6.66325' (correct)
- What is 663536 + 18966? | truth 682502 | before '672492' (wrong_value) | after '682502' (correct)
- Put together -931.9 and 381. | truth -550.9 | before '872' (wrong_value) | after '-550.9' (correct)
- Sum 0.06 and 68828705. | truth 68828705.06 | before 'The sum of 0.06 and 68828705 is:\n\n\\[\n0.06 + 68828705 = 68828711.06\n\\]\n\nSo the final numeric answer is \\(68828711.06\\).' (no_box) | after '68828705.06' (correct)
- 1 + -57149.8 | truth -57148.8 | before "The sum of 1 and -57149.8 is -57149.8.\n\nThis can be understood as follows:\n\n- Adding 1 to -57149.8 means moving one unit to the right on the number line from -57149.8.\n- Since we're dealing with negative numbers, moving left on the number line will result in a positive value.\n\nSo, when you add these two numbers together, you get a positive number that represents the net effect of adding 1 to a negative number." (no_box) | after '-57148.8' (correct)
- 2169.1358 + -80 | truth 2089.1358 | before "To solve the problem \\( 2169.1358 + (-80) \\), we need to follow these steps:\n\n1. **Understand the problem**: We have two numbers: \\( 2169.1358 \\) and \\( -80 \\). The goal is to add these two numbers together.\n\n2. **Align the decimal points**: When adding a negative number to a positive number, it's equivalent to subtracting the absolute value of the negative number from the absolute value of the positive number and then placing the minus sign at the end.\n\n3. **Perform the addition**:\n   - Align the numbers by their decimal points:\n     ```\n       2169.1358\n      - 80.0000\n     ```\n\n4. **Add the numbers column by column**:\n   - Start with the hundredths place: \\( 8 - 0 = 8 \\)\n   - Move to the tenths place: \\( 1 - 0 = 1 \\)\n   - Move to the units place: \\( 6 - 8 \\) (since 6 is less than 8, we need to borrow 1 from the tens place)\n     - Borrow 1 from the tens place: \\( 6 - 1 = 5 \\)\n     - Now, \\( 5 - 8 \\) (since 5 is less than 8, we need to borrow 1 from the hundreds place)\n       - Borrow 1 from the hundreds place: \\( 5 - 1 = 4 \\)\n     - Now, \\( 4 - 8 \\) (since 4 is less than 8, we need to borrow 1 from the thousands place)\n       - Borrow 1 from the thousands place: \\( 4 - 1 = 3 \\)\n\n5. **Combine the results**:\n   - In the units place: \\( 6 - 8 \\) (since 6 is less than 8, we need to borrow 1 from the hundreds place)\n     - Borrow 1 from the hundreds place: \\( 6 - 1 = 5 \\)\n     - Now, \\( 5 - 8 \\) (since 5 is less than 8, we need to borrow 1 from the thousands place)\n       - Borrow 1 from the thousands place: \\( 5 - 1 = 4 \\)\n     - Now, \\( 4 -" (truncated) | after '2089.1358' (correct)
- What is -1.6 - 350.98843? | truth -352.58843 | before '-1671' (wrong_value) | after '-352.58843' (correct)
- What is -24751 - -7.37607? | truth -24743.62393 | before '24758.37607' (wrong_value) | after '-24743.62393' (correct)
- Add together -3 and 9157203. | truth 9157200 | before 'To add the numbers -3 and 9157203, we simply combine them:\n\n\\[\n-3 + 9157203 = 9157206\n\\]\n\nSo, the sum is \\(9157206\\).' (no_box) | after '9157200' (correct)
- Calculate -2390144 + -0.06. | truth -2390144.06 | before '0' (wrong_value) | after '-2390144.06' (correct)
- Add 0.24 and -181501574. | truth -181501573.76 | before '-181501574' (wrong_value) | after '-181501573.76' (correct)
- -26675+86009 | truth 59334 | before '112684' (wrong_value) | after '59334' (correct)
- What is -11.661 take away -2465? | truth 2453.339 | before '2463.339' (wrong_value) | after '2453.339' (correct)
- 17 + -0.2070457002 | truth 16.7929542998 | before 'To solve the expression \\( 17 + (-0.2070457002) \\), we need to follow these steps:\n\n1. **Understand the Expression**: The expression involves adding a positive number (17) and a negative number (-0.2070457002).\n\n2. **Add the Positive Number**: \n   \\[\n   17 + 0.2070457002 = 17.2070457002\n   \\]\n\n3. **Subtract the Negative Number**:\n   \\[\n   17.2070457002 - (-0.2070457002)\n   \\]\n   Subtracting a negative number is equivalent to adding its positive counterpart:\n   \\[\n   17.2070457002 + 0.2070457002 = 17.4140914004\n   \\]\n\nTherefore, the final result of the expression \\( 17 + (-0.2070457002) \\) is \\( 17.4140914004 \\).' (no_box) | after '16.7929542998' (correct)
- What is 3.297 - 1276638.5? | truth -1276635.203 | before "To solve the subtraction problem \\(3.297 - 1276638.5\\), we can follow these steps:\n\n1. **Align the decimal points**: Write both numbers one below the other, making sure they have the same number of decimal places.\n\n   \\[\n   \\begin{array}{r}\n   3.297 \\\\\n- 1276638.50 \\\\\n   \\hline\n   \\end{array}\n   \\]\n\n2. **Subtract starting from the rightmost digit**:\n   - The rightmost digit of \\(3.297\\) is \\(7\\).\n   - The rightmost digit of \\(1276638.5\\) is \\(5\\).\n\n   Subtract \\(5\\) from \\(7\\):\n   \\[\n   7 - 5 = 2\n   \\]\n   So, we write down \\(2\\) and carry over \\(1\\) to the next column.\n\n3. **Move to the next column**:\n   - Now we subtract \\(6\\) from \\(3\\) (since there's a carry-over of \\(1\\)):\n     \\[\n     3 - 6 = -3\n     \\]\n     Since we cannot perform this operation with negative numbers, we need to borrow from the next column.\n   \n   Borrowing from the next column means we move one place to the left, which is equivalent to adding \\(10\\) to the current number:\n   \\[\n   3 + 10 = 13\n   \\]\n   So, we write down \\(13\\) and carry over \\(1\\) to the next column.\n\n4. **Continue the process**:\n   - Now we subtract \\(6\\) from \\(3\\) again:\n     \\[\n     3 - 6 = -3\n     \\]\n     Again, we cannot perform this operation with negative numbers, so we need to borrow from the next column.\n   \n   Borrowing from the next column means we move one place to the left, which is equivalent to adding \\(10\\) to the current number:\n   \\[\n   3 + 10 = 13\n   \\]\n   So, we write down \\(13\\) and carry over \\(1\\) to the next column.\n\n5. **Final step**:\n   - Now we subtract \\(6\\) from \\(3\\) once more:\n     \\[\n     3 - 6 = -3\n     \\]" (truncated) | after '-1276635.203' (correct)
- What is 1.05787019 - 28.5? | truth -27.44212981 | before '10.05787019' (wrong_value) | after '-27.44212981' (correct)
- Sum -36.24 and -0.641. | truth -36.881 | before '-34.641' (wrong_value) | after '-36.881' (correct)
- Put together -157.2338281 and -0.2. | truth -157.4338281 | before '156.8' (wrong_value) | after '-157.4338281' (correct)
- Add together -172 and 566.01. | truth 394.01 | before '960.02' (wrong_value) | after '394.01' (correct)
- What is -0.02 - 0.173871558? | truth -0.193871558 | before '-0.293871558' (wrong_value) | after '-0.193871558' (correct)
- 0.3 + -107979085 | truth -107979084.7 | before '-10,797,908,2.6' (unreadable_box) | after '-107979084.7' (correct)
- -126+55695 | truth 55569 | before '55579' (wrong_value) | after '55569' (correct)
- What is -41116 - 283165? | truth -324281 | before '-324271' (wrong_value) | after '-324281' (correct)
- -324+-1310761 | truth -1311085 | before '-1310793' (wrong_value) | after '-1311085' (correct)
- Work out -0.09 - -1070924. | truth 1070923.91 | before '1070924.09' (wrong_value) | after '1070923.91' (correct)
- Calculate -4 + -47403183.8. | truth -47403187.8 | before '-47403227.8' (wrong_value) | after '-47403187.8' (correct)
- Calculate 26272.24 + -102. | truth 26170.24 | before '16272.24' (wrong_value) | after '26170.24' (correct)
- What is 10826 - -782.71? | truth 11608.71 | before '-11608.71' (sign_error) | after '11608.71' (correct)
- Work out -344 - -5274. | truth 4930 | before 'To solve the problem \\( -344 - (-5274) \\), we need to follow these steps:\n\n1. **Understand the operation**: The expression involves subtraction and addition of negative numbers. When you subtract a positive number from another negative number, it is equivalent to adding the absolute value of that positive number to its opposite.\n\n2. **Calculate the absolute values**:\n   - The absolute value of \\(-5274\\) is \\(5274\\).\n   - The absolute value of \\(-344\\) is also \\(5274\\).\n\n3. **Add the absolute values**:\n   \\[\n   5274 + 5274 = 10548\n   \\]\n\n4. **Apply the sign change**:\n   Since we are subtracting a larger number (5274) from a smaller number (344), the result will be negative.\n\nTherefore, the final answer is:\n\\[\n-344 - (-5274) = -10548\n\\]' (no_box) | after '4930' (correct)
- What is the distance between 4566.3 and 1.68? | truth 4564.62 | before 'To find the distance between two numbers on a number line, you simply subtract one number from the other. In this case, we need to calculate the distance between 4566.3 and 1.68.\n\n\\[\n4566.3 - 1.68 = 4564.62\n\\]\n\nSo, the distance between 4566.3 and 1.68 is **4564.62**.' (no_box) | after '4564.62' (correct)

### broken

- Calculate -27228 - 4779. | truth -32007 | before '-32007' (correct) | after '-31907' (wrong_value)
- Work out 323523709 + 0.2. | truth 323523709.2 | before '323523709.2' (correct) | after '323523711.2' (wrong_value)
- Calculate 7962.269 - -0.13. | truth 7962.399 | before '7962.399' (correct) | after '7962.409' (wrong_value)

### still_wrong

- Work out -0.05 - -14.25507947. | truth 14.20507947 | before '14.20457947' (wrong_value) | after '13.20457947' (wrong_value)
- What is 279.76 minus 7898? | truth -7618.24 | before '5197' (wrong_value) | after '-7619.24' (wrong_value)
- What is the difference between 11 and 10244.58? | truth 10233.58 | before 'The difference between 11 and 10244.58 is 10243.58.\n\nTo explain this to you simply:\n- The number 11 is one less than 12.\n- The number 10244.58 is greater than 10244 but less than 10245.\n\nSo, when we subtract 11 from 10244.58, we get 10243.58. This means that 11 is exactly 10243.58 units away from 10244.58 on the number line.' (no_box) | after '-10233.58' (sign_error)
- Calculate -3.876655 + -46. | truth -49.876655 | before '15' (wrong_value) | after '49.876655' (sign_error)
- Put together -1421259 and -231. | truth -1421490 | before '1423600' (wrong_value) | after '-1421480' (wrong_value)
- Add 41499 and -3487. | truth 38012 | before 'To add the numbers \\(41499\\) and \\(-3487\\), we can follow these steps:\n\n1. **Align the numbers by their decimal points:**\n   \\[\n   \\begin{array}{r}\n     41499 \\\\\n   + (-3487) \\\\\n   \\end{array}\n   \\]\n\n2. **Start from the rightmost digit (the hundredths place):**\n   \\[\n   \\begin{array}{r}\n     41499 \\\\\n   + (-3487) \\\\\n   \\hline\n   \\end{array}\n   \\]\n   The digits to be added here are \\(9\\) and \\(-7\\).\n\n3. **Subtract the digits in the hundredths place:**\n   \\[\n   9 - 7 = 2\n   \\]\n\n4. **Move to the next column to the tenths place:**\n   \\[\n   \\begin{array}{r}\n     41499 \\\\\n   + (-3487) \\\\\n   \\hline\n     26012 \\\\\n   \\end{array}\n   \\]\n   Here, the digits to be subtracted are \\(9\\) and \\(-7\\).\n\n5. **Subtract the digits in the tenths place:**\n   \\[\n   4 - 7 = -3\n   \\]\n\n6. **Move to the next column to the units place:**\n   \\[\n   \\begin{array}{r}\n     41499 \\\\\n   + (-3487) \\\\\n   \\hline\n     26012 \\\\\n   -3487 \\\\\n   \\hline\n     22525 \\\\\n   \\end{array}\n   \\]\n   Here, the digits to be subtracted are \\(9\\) and \\(-7\\).\n\n7. **Move to the tens place:**\n   \\[\n   \\begin{array}{r}\n     41499 \\\\\n   + (-3487) \\\\\n   \\hline\n     26012 \\\\\n   -3487 \\\\\n   \\hline\n     22525 \\\\\n   -3487 \\\\\n   \\hline\n     22525 \\\\\n   -3487 \\\\\n   \\hline\n     22525 \\\\\n   -34' (truncated) | after '37912' (wrong_value)
- What is the difference between -170 and 0.153475? | truth 170.153475 | before '-170.153475' (sign_error) | after '-170.153475' (sign_error)
- What is -2116411.9159 + -4? | truth -2116415.9159 | before '2116415.9159' (sign_error) | after '-2116412.9159' (wrong_value)
- Add together -0.25027 and 9.425. | truth 9.17473 | before '7.67527' (wrong_value) | after '8.17473' (wrong_value)
- -4550218.41 - -13 | truth -4550205.41 | before 'The numbers you provided are:\n\n\\[\n-4550218.41, -13\n\\]\n\nThese two numbers do not have any meaningful relationship or numerical value that can be easily interpreted as they represent different types of data (negative and positive). They could potentially be part of a larger dataset where one is the temperature and the other is an identifier for some kind of entity.\n\nIf we were to provide a brief explanation, it might be something like:\n\n"Given these two numbers, there\'s no apparent connection between them. They appear to be random floating-point values representing either negative temperatures or identifiers."\n\nHowever, if we need to provide a specific numerical answer based on the information given, I would say:\n\n**None of the provided numbers have a meaningful numerical value.**\n\nThis conclusion is drawn from the fact that both numbers are negative, which doesn\'t inherently imply anything about their meaning or relationship with each other.' (no_box) | after '-4550217.41' (wrong_value)
- What is -0.100758 less than -0.074? | truth 0.026758 | before '-0.100758' (wrong_value) | after '-0.026758' (sign_error)
- Put together 338743 and 356. | truth 339099 | before "To solve the problem of putting together 338743 and 356, we need to add these two numbers together.\n\nFirst, let's break down each number into its place values:\n- \\(338743\\) can be written as \\(30000 + 3000 + 800 + 70 + 4 + 3\\).\n- \\(356\\) can be written as \\(300 + 50 + 6\\).\n\nNow, let's add these place values step by step:\n\n1. **Thousands place:**\n   - \\(30000 + 3000 = 33000\\)\n\n2. **Hundreds place:**\n   - \\(3000 + 50 = 3050\\)\n   - Add the remaining digits from the tens and units places:\n     - \\(800 + 50 = 850\\)\n     - Add the remaining digits from the tens and units places:\n       - \\(70 + 6 = 76\\)\n\n3. **Tens place:**\n   - \\(300 + 0 = 300\\)\n   - Add the remaining digits from the hundreds and units places:\n     - \\(80 + 0 = 80\\)\n\n4. **Units place:**\n   - \\(3 + 6 = 9\\)\n\nNow, combine all these results:\n\\[33000 + 3050 + 850 + 76 + 300 + 80 + 9\\]\n\nLet's perform the addition step by step again for clarity:\n- First, add the thousands place: \\(30000 + 3000 = 33000\\)\n- Next, add the hundreds place: \\(3000 + 50 = 3050\\)\n- Then, add the tens place: \\(800 + 50 = 850\\)\n- Next, add the units place: \\(70 + 6 = 76\\)\n- Finally, add the remaining digits from the hundreds and units places: \\(300 + 0 = 300\\), then \\(80 + 0 = 80\\), and finally \\(300 + 80 = 380\\)\n\nSo" (truncated) | after '339109' (wrong_value)
- What is the difference between -1253.31 and 23.5? | truth 1276.81 | before '-1276.81' (sign_error) | after '-1276.81' (sign_error)
- What is the difference between -5392143085 and 0.1? | truth 5392143085.1 | before "The difference between -5392143085 and 0.1 is:\n\n-5392143086\n\nExplanation:\nTo find the difference between two numbers, you subtract one from the other. In this case, we need to subtract 0.1 from -5392143085.\n\nHere's how it works step-by-step:\n\n1. Start with -5392143085.\n2. Subtract 0.1 from it: \n   \\[\n   -5392143085 - 0.1 = -5392143085.1\n   \\]\n\nSo, the result is -5392143086. This means that when you move 5392143085 units to the left on the number line, you end up at -5392143086." (no_box) | after '-5392143085.1' (sign_error)
- Total of -1669715628 and 33. | truth -1669715595 | before '-1669715295' (wrong_value) | after '-1669715295' (wrong_value)
- What is 139 plus -8966109? | truth -8965970 | before '-8965969' (wrong_value) | after '-8966069' (wrong_value)
- What is -1040.52799 less than 567? | truth 1607.52799 | before '-1597.52799' (wrong_value) | after '-1507.52799' (wrong_value)
- Total of -10136 and -56. | truth -10192 | before '-10292' (wrong_value) | after '-10202' (wrong_value)
