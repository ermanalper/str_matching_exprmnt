from collections import defaultdict
import time
import argparse
import sys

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


    new_shift = [0] * (m + 1)
    new_shift[m] = shift[0]
    for k in range(m):
        new_shift[k] = shift[m - k]

    return new_shift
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
    #        print('j = ', j)
            comparisons += 1
            if text[i + j] != pattern[j]:
                break
            j -= 1
           # print("hey")
 #       print('hey')
        if j < 0:
            # Full match — shift[m] handles overlapping correctly
            matches.append(i)
            '''
            print(good_suffix_table)
            print(good_suffix_table[m])
            print(m)
            '''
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
      #  print('i = ', i)

    return matches, comparisons


# --- NEW CODE START ---

# 1. TIMING FUNCTIONS
# Measures the search time of each algorithm in milliseconds and returns results together.

def timed_brute_force(pattern: str, text: str) -> dict:
    """
    Runs the brute-force algorithm and measures elapsed time.
    :return: {'indices': [...], 'comparisons': int, 'time_ms': float}
    """
    start = time.perf_counter()
    indices, comparisons = brute_force(pattern, text)
    end = time.perf_counter()
    elapsed_ms = (end - start) * 1000
    return {
        'indices': indices,
        'comparisons': comparisons,
        'time_ms': elapsed_ms
    }


def timed_horspools(pattern: str, text: str) -> dict:
    """
    Runs Horspool's algorithm and measures elapsed time.
    :return: {'indices': [...], 'comparisons': int, 'time_ms': float}
    """
    bad_sym_table = _get_bad_sym_table(pattern)
    start = time.perf_counter()
    indices, comparisons = horspools(pattern, text, bad_sym_table)
    end = time.perf_counter()
    elapsed_ms = (end - start) * 1000
    return {
        'indices': indices,
        'comparisons': comparisons,
        'time_ms': elapsed_ms
    }


def timed_boyer_moore(pattern: str, text: str) -> dict:
    """
    Runs the Boyer-Moore algorithm and measures elapsed time.
    :return: {'indices': [...], 'comparisons': int, 'time_ms': float}
    """
    start = time.perf_counter()
    indices, comparisons = boyer_moore(pattern, text)
    end = time.perf_counter()
    elapsed_ms = (end - start) * 1000
    return {
        'indices': indices,
        'comparisons': comparisons,
        'time_ms': elapsed_ms
    }


# 2. HTML OUTPUT GENERATION FUNCTION
# Highlights matched positions with the <mark> tag and writes the result to an .html file.
# Note: This function is not included in the reported search time (assignment requirement, item 3).

def generate_highlighted_html(text: str, pattern: str, indices: list, output_path: str) -> None:
    """
    Wraps all matched pattern positions with <mark> tags and saves the result as an HTML file.
    Correctly handles overlapping matches.

    :param text: Original raw HTML text
    :param pattern: The pattern that was searched
    :param indices: List of match start indices (returned by timed_* functions)
    :param output_path: Path to save the output HTML file (e.g. 'output.html')
    """
    if not indices:
        # No matches found -- write the original text as-is
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        return

    pattern_len = len(pattern)
    result = []
    prev_end = 0  # End position of the previous match

    for start in sorted(indices):
        end = start + pattern_len

        if start < prev_end:
            # Overlapping match: skip positions already covered by a previous <mark>
            pass
        else:
            # Append text before the match
            result.append(text[prev_end:start])
            # Wrap the matched portion with <mark>
            result.append('<mark>')
            result.append(text[start:end])
            result.append('</mark>')
            prev_end = end

    # Append the remaining text after the last match
    result.append(text[prev_end:])

    highlighted_text = ''.join(result)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(highlighted_text)


# 3. TABLE PRINTING FUNCTIONS
# Prints the bad symbol table and good suffix table in a formatted layout.

def print_bad_symbol_table(pattern: str) -> None:
    """
    Computes and prints the bad symbol (bad character) table for the given pattern.
    Used by both Horspool's and Boyer-Moore algorithms.

    :param pattern: The search pattern
    """
    bad_sym_table = _get_bad_sym_table(pattern)
    m = len(pattern)

    print(f"\n  Bad Symbol Table (pattern: '{pattern}'):")
    print(f"  {'Character':<12} {'Shift'}")
    print(f"  {'-'*20}")

    # Print characters explicitly stored in the table
    for char, shift in sorted(bad_sym_table.items()):
        print(f"  {repr(char):<12} {shift}")

    # Show the default shift value for all other characters
    default_shift = m  # defaultdict lambda returns n+1 = (m-1)+1 = m
    print(f"  {'(others)':<12} {default_shift}")


def print_good_suffix_table(pattern: str) -> None:
    """
    Computes and prints the good suffix table for the given pattern.
    Used only by the Boyer-Moore algorithm.

    Table index k represents the shift amount when k characters from the right have matched:
      - k=0  -> no characters matched
      - k=m  -> full match

    :param pattern: The search pattern
    """
    good_suffix_table = _get_strong_good_suffix_table(pattern)
    m = len(pattern)

    print(f"\n  Good Suffix Table (pattern: '{pattern}'):")
    print(f"  {'k (number of matched characters)':<34} {'Shift'}")
    print(f"  {'-'*42}")

    for k, shift in enumerate(good_suffix_table):
        if k == 0:
            label = f"k=0  (no match)"
        elif k == m:
            label = f"k={k}  (full match)"
        else:
            suffix = pattern[m - k:]
            label = f"k={k}  (last {k} chars: '{suffix}')"
        print(f"  {label:<34} {shift}")


def print_all_tables(pattern: str) -> None:
    """
    Prints both the bad symbol table and the good suffix table in one call.
    Convenient for reporting purposes.

    :param pattern: The search pattern
    """
    print(f"\n{'='*45}")
    print(f"  Pattern: '{pattern}'  (length: {len(pattern)})")
    print(f"{'='*45}")
    print_bad_symbol_table(pattern)
    print_good_suffix_table(pattern)


# 4. FILE READING FUNCTION
# Reads an HTML file from disk and returns its content as a string.
# Note: File reading time is not included in the reported search time (assignment requirement, item 3).

def read_html_file(file_path: str) -> str:
    """
    Reads the HTML file at the given path and returns its content as a string.
    Prints an error message if the file is not found or cannot be read.

    :param file_path: Path to the HTML file to read (e.g. 'input.html')
    :return: Raw text content of the file
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"  File read: '{file_path}'  ({len(content):,} characters)")
        return content
    except FileNotFoundError:
        print(f"  ERROR: File not found -> '{file_path}'")
        return ""
    except UnicodeDecodeError:
        # If UTF-8 fails, retry with latin-1 (needed for some downloaded HTML files)
        try:
            with open(file_path, 'r', encoding='latin-1') as f:
                content = f.read()
            print(f"  File read (latin-1): '{file_path}'  ({len(content):,} characters)")
            return content
        except Exception as e:
            print(f"  ERROR: Could not read file -> {e}")
            return ""


# 5. RESULTS REPORTING FUNCTION
# Runs all three algorithms and prints a side-by-side comparison table.

def print_results(pattern: str, text: str, output_prefix: str = "output") -> None:
    """
    Runs all three algorithms on the given pattern and text,
    prints results in a side-by-side comparison table, and
    generates a separate highlighted HTML output file for each algorithm.

    :param pattern:        The search pattern
    :param text:           The raw text to search in
    :param output_prefix:  Prefix for output HTML filenames (e.g. 'output' -> 'output_bf.html')
    """
    # --- Print preprocessing tables ---
    print_all_tables(pattern)

    # --- Run all three algorithms ---
    bf_result = timed_brute_force(pattern, text)
    hp_result = timed_horspools(pattern, text)
    bm_result = timed_boyer_moore(pattern, text)

    # --- Side-by-side comparison table ---
    print(f"\n  {'Algorithm':<20} {'Matches':>10} {'Comparisons':>14} {'Time (ms)':>12}")
    print(f"  {'-'*60}")
    print(f"  {'Brute Force':<20} {len(bf_result['indices']):>10} {bf_result['comparisons']:>14} {bf_result['time_ms']:>12.4f}")
    print(f"  {'Horspool':<20} {len(hp_result['indices']):>10} {hp_result['comparisons']:>14} {hp_result['time_ms']:>12.4f}")
    print(f"  {'Boyer-Moore':<20} {len(bm_result['indices']):>10} {bm_result['comparisons']:>14} {bm_result['time_ms']:>12.4f}")

    # --- Generate HTML output files ---
    bf_output = f"{output_prefix}_bf.html"
    hp_output = f"{output_prefix}_hp.html"
    bm_output = f"{output_prefix}_bm.html"

    generate_highlighted_html(text, pattern, bf_result['indices'], bf_output)
    generate_highlighted_html(text, pattern, hp_result['indices'], hp_output)
    generate_highlighted_html(text, pattern, bm_result['indices'], bm_output)

    print(f"\n  HTML outputs: '{bf_output}', '{hp_output}', '{bm_output}'")


# 6. ASSIGNMENT TEST CASES
# Automatically runs the 4 small test cases specified in the assignment and reports results.

def run_test_cases(output_dir: str = ".") -> None:
    """
    Runs the 4 test cases specified in the assignment in order:
      - Test 1: Single match
      - Test 2: Multiple matches
      - Test 3: Overlapping matches
      - Test 4: No match

    Reports all three algorithms' results and generates HTML output for each test case.

    :param output_dir: Directory to save HTML output files (default: current directory)
    """
    test_cases = [
        {
            'name': 'Test 1 - Single Match',
            'text': '<HTML><BODY>WHICH_FINALLY_HALTS. _ _ AT_THAT POINT \n</BODY></HTML>',
            'pattern': 'AT_THAT',
            'prefix': f"{output_dir}/test1"
        },
        {
            'name': 'Test 2 - Multiple Matches',
            'text': '<HTML><BODY>ABC_AT_THAT_XYZ_AT_THAT_END</BODY></HTML>',
            'pattern': 'AT_THAT',
            'prefix': f"{output_dir}/test2"
        },
        {
            'name': 'Test 3 - Overlapping Matches',
            'text': '<HTML><BODY>AAAAAA</BODY></HTML>',
            'pattern': 'AAA',
            'prefix': f"{output_dir}/test3"
        },
        {
            'name': 'Test 4 - No Match',
            'text': '<HTML><BODY>THIS_IS_A_TEST</BODY></HTML>',
            'pattern': 'XYZ',
            'prefix': f"{output_dir}/test4"
        },
    ]

    for tc in test_cases:
        print(f"\n{'='*55}")
        print(f"  {tc['name']}")
        print(f"  Text   : {tc['text']}")
        print(f"  Pattern: '{tc['pattern']}'")
        print(f"{'='*55}")
        print_results(tc['pattern'], tc['text'], output_prefix=tc['prefix'])




if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--html_path", type=str, required=True)
    parser.add_argument("--pattern", type=str, required=True)
    parser.add_argument("--run_offline_tests", action="store_true")
    args = parser.parse_args()
    errors = []

    if not args.html_path:
        errors.append("HTML file path is missing (--html_path)")
    if not args.pattern:
        errors.append("Target pattern is missing (--pattern)")

    if errors:
        print("Error:")
        for e in errors:
            print(f"- {e}")
        print("Example usage: python3 main.py --html_path file.html --pattern ABCDABCD --run_offline_tests ")
        print("or: python3 main.py --html_path file.html --pattern TARGET_PATTERN")

        sys.exit(1)

    args = parser.parse_args()
    if args.run_offline_tests:
        print("----- BEGINNING OF OFFLINE HARDCODED TESTS -----")
        run_test_cases()
        print("----- END OF OFFLINE HARDCODED TESTS -----")

    text = read_html_file(args.html_path)
    pattern = args.pattern
    print("----- BEGINNING OF HTML SEARCH -----")
    print_results(pattern, text)
    print("----- END OF HTML SEARCH -----")



