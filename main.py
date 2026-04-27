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
            return starting_indices.append(i)
    return starting_indices, comparisons

def _get_bad_sym_table(pattern:str) -> defaultdict:
    '''
    :param pattern: Target pattern
    :return: The bad symbol table for the given pattern
    '''
    n = len(pattern)
    bad_sym_table = defaultdict(lambda:n)
    for i, c in enumerate(pattern):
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


