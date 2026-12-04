import re

import Levenshtein
from rapidfuzz import fuzz

# https://github.com/zarifaziz/ocr-consensus/blob/main/src/ocr_extraction/consensus_pipeline.py
# https://www.geeksforgeeks.org/python/introduction-to-python-levenshtein-module/
# https://www.flagright.com/post/jaro-winkler-vs-levenshtein-choosing-the-right-algorithm-for-aml-screening


class ResultProcessor:
    def __init__(self):
        self.employees = {
            "Mikael Omlid": 1,
            "Marco Illein": 2,
            "Sebastian Gunther": 3,
            "Wiebe de Rijk": 4,
            "Jordi Torrecillas": 5,
            "Floris Hoogstijn": 6,
            "Tom Muir": 7,
            "Tengel Aas Sandtro": 8,
            "Albert Einstein": 9,
            "Isaac Newton": 10,
        }
        self.candidate_comparison_storage = {}

    def debug_compare_algorithms(self, result):
        algorithms = {
            "Levenshtein Ratio": lambda a, b: Levenshtein.ratio(a, b),
            "Jaro": lambda a, b: Levenshtein.jaro(a, b),
            "Jaro-Winkler": lambda a, b: Levenshtein.jaro_winkler(a, b),
            "RapidFuzz Ratio": lambda a, b: fuzz.ratio(a, b) / 100,
            "RapidFuzz Partial": lambda a, b: fuzz.partial_ratio(a, b) / 100,
            "RapidFuzz Token Sort": lambda a, b: fuzz.token_sort_ratio(a, b) / 100,
            "RapidFuzz WRatio": lambda a, b: fuzz.WRatio(a, b) / 100,
        }

        print("\n" + "=" * 80)
        print(f"OCR Result: '{result}'")
        print("=" * 80)

        for algorithm_name, algorithm in algorithms.items():
            print(f"\n--- {algorithm_name} ---")

            scores = {
                candidate: algorithm(result, candidate) for candidate in self.employees
            }

            sorted_scores = sorted(
                scores.items(),
                key=lambda item: item[1],
                reverse=True,
            )

            for candidate, score in sorted_scores[:5]:
                print(f"{score:>6.2%}  {candidate}")

            best_candidate, best_score = sorted_scores[0]
            print(f"\nBEST -> {best_candidate} ({best_score:.2%})")

    def process_multiple_strings(self, results):

        best_employee = None
        best_similarity = 0.0

        for result in results:
            self.candidate_comparison_storage.clear()
            for current_candidate in self.employees:
                self.candidate_comparison_storage[current_candidate] = (
                    Levenshtein.jaro_winkler(
                        result.lower().strip(), current_candidate.lower().strip()
                    )
                )

            best_match_name, best_match_score = max(
                self.candidate_comparison_storage.items(), key=lambda k: k[1]
            )

            print(f"{result} -> {best_match_name} ({best_match_score:.2%})")

            if best_match_score > best_similarity:
                best_similarity = best_match_score
                best_employee = best_match_name

        print(f"\nBEST OVERALL: {best_employee} ({best_similarity:.2%})")

        if best_similarity < 0.65:
            return "11"

        return self.employees[best_employee]

    def process_single_string(self, result):
        self.candidate_comparison_storage.clear()
        for current_candidate in self.employees:
            self.candidate_comparison_storage[current_candidate] = (
                Levenshtein.jaro_winkler(result, current_candidate)
            )
        # https://stackoverflow.com/questions/268272/getting-key-with-maximum-value-in-dictionary
        best_match_name, best_match_score = max(
            self.candidate_comparison_storage.items(), key=lambda k: k[1]
        )
        print(f"Best match: {best_match_name} ({best_match_score:.2%})")
        if best_match_score < 0.65:
            return "11"
        return self.employees[best_match_name]
