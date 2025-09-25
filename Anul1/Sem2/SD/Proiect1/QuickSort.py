import time

def FirstElement(v, start, end):
    return start

def MidElement(v, start, end):
    return (start + end - 1) // 2

def MedianOfThree(v, start, end):
    end -= 1
    mid = (start + end) // 2

    median = max([(v[x], x) for x in (start, mid, end)])[1]

    if median == start:
        return max([(v[x], x) for x in (mid, end)])[1]
    
    if median == end:
        return max([(v[x], x) for x in (start, mid)])[1]

    return max([(v[x], x) for x in (start, end)])[1]

def MedianOfFive(v, start, end):
    end -= 1
    mid = (start + end) // 2
    smallMid = (start + mid) // 2
    bigMid = (mid + end) // 2

    median = max([(v[x], x) for x in (start, smallMid, mid, bigMid, end)])[1]

    if median == start:
        return max([(v[x], x) for x in (smallMid, mid, bigMid, end)])[1]

    if median == smallMid:
        return max([(v[x], x) for x in (start, mid, bigMid, end)])[1]

    if median == mid:
        return max([(v[x], x) for x in (start, smallMid, bigMid, end)])[1]

    if median == bigMid:
        return max([(v[x], x) for x in (start, smallMid, mid, end)])[1]

    if median == end:
        return max([(v[x], x) for x in (start, smallMid, mid, bigMid)])[1]

def Pivot(v, start, end, selection_function):
    p = selection_function(v, start, end)
    v[start], v[p] = v[p], v[start]

    left = start
    right = end - 1

    stepLeft = 0
    stepRight = 1

    while left < right:
        if v[left] > v[right]:
            v[left], v[right] = v[right], v[left]
            stepLeft, stepRight = stepRight, stepLeft

        left += stepLeft
        right -= stepRight

    if stepLeft == 0:
        return left
    return right

def QuickSort(v, start, end, selection_function):
    if start >= end:
        return
    
    p = Pivot(v, start, end, selection_function)
    QuickSort(v, start, p, selection_function)
    QuickSort(v, p + 1, end, selection_function)

if __name__ == "__main__":
    selection_function = MedianOfFive

    v = [1, 8, 2, 6, 10, 3, 87, 1, 0, -1, -1, -1, 5, 8, 3, 9, 10, 45, 1, 7, 32] * 100
    start_time = time.time()
    QuickSort(v, 0, len(v), selection_function)
    end_time = time.time()
    print(end_time - start_time)

    v = [i for i in range(7500)]
    start_time = time.time()
    QuickSort(v, 0, len(v), selection_function)
    end_time = time.time()
    print(end_time - start_time)