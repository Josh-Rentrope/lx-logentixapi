import functools
def compare(item1, item2):
    if item1[-1] < item2[-1]:
        return -1
    elif item1[-1] > item2[-1]:
        return 1
    else:
        return 0

sorted(lst, key=functools.cmp_to_key(compare))
