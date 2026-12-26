# Lab 4: The vector unit

The grid only multiplies and adds. Everything else in a network happens beside it: activation functions, adding two layers together, pooling. You build one lane of the unit that does this. Plan on about 7 hours.

Slides: [week 4](../slides.pdf). Run every command from this folder.

| File | What it is |
| --- | --- |
| `starter/vector.v` | Part A: ReLU, saturating add, table lookup, 2 × 2 max pooling. You write it. |
| `starter/tables.py` | Part B: fill the lookup table for any function. You write it. |
| `common/tb.v` | Streams data with gaps. Do not edit. |
| `check.py` | Runs the tests. |

## Part A

The three element-wise operations are short. Max pooling is the interesting one: the pixels arrive one at a time in row order, so you have to remember something from the row above. Work out the smallest memory that is enough for an image 64 wide.

    python3 check.py a

## Part B

An int8 input has only 256 possible values, so **any** function of one input fits in a 256-entry table. Fill it for the given scales.

    python3 check.py b

**Hand in:** both files, the size of your pooling memory with a reason, and a note on why softmax does not fit in one table.
