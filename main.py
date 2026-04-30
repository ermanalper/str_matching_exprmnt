from collections import defaultdict


def brute_force(target:str, text:str) -> (list, int):
    '''
    If target does not exist in text, then returns ({}, X), where X is the number of comparisons
    :param target: Target string to be found
    :param text: Text to be searched
    :return: (starting_indices_of_all_occurrences, number_of_comparisons)
    '''
    tar_len, txt_len = len(target), len(text)
    end = txt_len - tar_len + 1
    comparisons = 0
    starting_indices = []
    for i in range(end):
        # i is the starting index at text
        matched = True
        for j in range(tar_len):
            # j is the current char at target
            comparisons += 1
            if text[i + j] != target[j]:
                matched = False
                break
        if matched:
            starting_indices.append(i)
    return starting_indices, comparisons

def _get_bad_sym_table(pattern:str) -> defaultdict:
    '''
    :param pattern: Target pattern
    :return: The bad symbol table for the given pattern
    '''
    n = len(pattern) - 1
    bad_sym_table = defaultdict(lambda:n + 1)
    for i in range(n):
        c = pattern[i]
        bad_sym_table[c] = n - i
    return bad_sym_table


def horspools(target: str, text: str, bad_sym_table: defaultdict) -> (list, int):
    '''
    :param target: Target string to be found
    :param text: Text to be searched
    :param bad_sym_table: Bad symbol table of the target string
    :return: (starting_indices_of_all_occurrences, number_of_comparisons)
    '''
    m = len(target)
    n = len(text)
    indices = []
    comparisons = 0
    if m == 0 or m > n:
        return indices, comparisons
    i = 0  # Starting index of the target pattern on the text
    while i <= n - m:
        matched = True

        # Search through the indices of the target
        for j in range(m - 1, -1, -1):
            comparisons += 1
            if text[i + j] != target[j]:
                matched = False
                break
        if matched:
            indices.append(i)

        # Find the amount of shifting using the last character that is compared
        shift_char = text[i + m - 1]
        i += bad_sym_table[shift_char]

    return indices, comparisons


def _get_strong_good_suffix_table(pattern: str) -> list[int]:
    '''
    :param pattern: Target pattern
    :return: Strong good suffix table of the pattern. return[0] is used when no match, return[-1] is used when fully matched
    '''
    m = len(pattern)

    shift = [0] * (m + 1) #shift[k] is the amount of shifting needed when a mismatch occurs in the kth index
    # Border is the longest substring that is both the suffix and the prefix of the pattern
    ''' eg.
    pattern = "A B C A B"
    index   =  0 1 2 3 4   (m = 5)
    
    bpos[5] = 6   (sentinel)
    bpos[4] = 6   ← "B"    → no border
    bpos[3] = 6   ← "AB"   → no border
    bpos[2] = 6   ← "CAB"  → no border
    bpos[1] = 4   ← "BCAB" → border "B" → 4th index → bpos[1] = 4
    bpos[0] = 3   ← "ABCAB"→ border "AB" → 3rd index → bpos[0] = 3
    '''
    bpos = [0] * (m + 1)  # borders

    i, j = m, m + 1
    bpos[i] = j
    while i > 0:
        while j <= m and pattern[i - 1] != pattern[j - 1]:
            if shift[j] == 0:
                shift[j] = j - i
            j = bpos[j]
        i -= 1
        j -= 1
        bpos[i] = j

    j = bpos[0]
    for i in range(m + 1):
        if shift[i] == 0:
            shift[i] = j
        if i == j:
            j = bpos[j]

    shift = [0] * (m + 1)
    shift[m] = shift[0]
    for k in range(m):
        shift[k] = shift[m - k]

    return shift
def boyer_moore(pattern: str, text: str) -> (list, int):
    '''
    :param pattern: Target pattern
    :param text: Text to search
    :return: (starting_indices_of_all_occurrences, number_of_comparisons)
    '''
    m = len(pattern)
    n = len(text)

    if m == 0 or m > n:
        return [], 0

    bad_sym_table = _get_bad_sym_table(pattern)
    good_suffix_table = _get_strong_good_suffix_table(pattern)

    matches = []
    comparisons = 0
    i = 0  # current alignment in text

    while i <= n - m:
        #window goes left to right
        j = m - 1  # right to left comparison

        while j >= 0:
            comparisons += 1
            if text[i + j] != pattern[j]:
                break
            j -= 1

        if j < 0:
            # Full match — shift[m] handles overlapping correctly
            matches.append(i)
            i += good_suffix_table[m]
        else:
            # Mismatch: m - 1 - j chars from right match
            matched_count = m - 1 - j

            # Bad character shift:
            # bad_sym_table[c] = (m-1) - rightmost_index  →  rightmost_index = (m-1) - bad_sym_table[c]
            c = text[i + j]
            rightmost_index = (m - 1) - bad_sym_table[c]
            bad_char_shift = max(1, j - rightmost_index)

            # Good suffix shift
            good_suffix_shift = good_suffix_table[matched_count]

            i += max(bad_char_shift, good_suffix_shift)

    return matches, comparisons

