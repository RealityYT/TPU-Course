"""Lab 7, Part C: a smaller network that learns from a bigger one.

You have a trained network (the teacher), 500 pictures with labels, and 2,500
pictures nobody has labelled. Train a network with at most 8 hidden values,
which needs half as many passes through the grid as the teacher's 16.

A model is a dict of plain lists: W1 (hidden x 64), b1, W2 (10 x hidden), b2.
common/digits.py shows how the teacher was trained. `import digits` works here.
Python 3 alone is enough; keep the whole function under a minute.
"""
import digits

def train_small(teacher, labelled, unlabelled):
    """labelled is a list of (picture, digit); unlabelled is a list of pictures.
    Return the trained small model."""
    raise NotImplementedError
