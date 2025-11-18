import re
import string
class LLMRegex:
    def __init__(self):
        self._STOP_WORDS = {
            "the", "of", "and", "with", "in", "on", "for", "to", "a", "an", "at",
            "is", "are", "by", "from", "as", "this", "that", "was"
        }
    
    
    def count_ordered_match(self,text_tokens: list[str], keyword_tokens: list[str]) -> int:
        i = 0
        j = 0
        while i < len(text_tokens) and j < len(keyword_tokens):
            if text_tokens[i] == keyword_tokens[j]:
                j += 1
            i += 1
        return j

    def filter_stop_words(self,tokens: list[str]) -> list[str]:
        return [t for t in tokens if t not in self._STOP_WORDS]

    def contains_contiguous_sublist(text_tokens: list[str], keyword_tokens: list[str]) -> bool:
        n = len(text_tokens)
        k = len(keyword_tokens)
        for i in range(n - k + 1):
            if text_tokens[i:i + k] == keyword_tokens:
                return True
        return False

    
    def best_token_overlap_match(self,text: str, code_and_keywords: list[tuple[str, str]]) -> str:
        punctuation_to_space = string.punctuation.replace('%', '')
        translator = str.maketrans({p: " " for p in punctuation_to_space})

        text_clean = text.translate(translator).lower()
        tokens = [t.strip() for t in text_clean.split() if t.strip()]
        text_tokens = self.filter_stop_words(tokens)

        best_code = None
        best_score = (False, 0, 0)

        for code, keyword in code_and_keywords:
            keyword_tokens = keyword.translate(translator).lower().split()
            keyword_tokens = self.filter_stop_words(keyword_tokens)

            if not keyword_tokens:
                continue

            ordered_count = self.count_ordered_match(text_tokens, keyword_tokens)

            if ordered_count == 0:
                continue

            is_full = ordered_count == len(keyword_tokens) and len(keyword_tokens) >= 2
            is_contiguous = self.contains_contiguous_sublist(text_tokens, keyword_tokens)

            score = (is_full, is_contiguous, ordered_count, len(keyword_tokens))

            if score > best_score:
                best_score = score
                best_code = code

        return best_code
        
    def setValidCodesAndCode_andKeywords(self, valid_codes: list[str], code_and_keywords: dict[str, str]):
        self.valid_codes = valid_codes
        self.code_and_keywords = list(code_and_keywords)
        
    def HistologyRegex(self,predict: string) -> dict: 
        matches = re.findall(r'\bM-(\d{4})\b', predict, re.IGNORECASE)
        if matches:
            predict = matches[-1]
        else:
            matches = re.findall(r'\b(\d{4})\b', predict)
            if matches:
                flag = False
                for m in reversed(matches):
                    if m in self.valid_codes:
                        flag = True
                        predict = m
                        break
                if flag == False:
                    if predict != 'NA':
                        predict_lower = predict.lower()
                        matched_code = None
                        matched_code = self.best_token_overlap_match(predict_lower, self.code_and_keywords)
                        if matched_code:
                            predict = matched_code
                        else:
                            predict = 'NA'
            else:
                if predict != 'NA':
                    predict_lower = predict.lower()
                    matched_code = None
                    matched_code = self.best_token_overlap_match(predict_lower, self.code_and_keywords)
                    if matched_code:
                        predict = matched_code
                    else:
                        predict = 'NA'
        return predict
    
    def pathTRegex(self,predict: string) -> string:
        predict = predict.replace('T', '').strip().upper()
        return predict
    def pathNRegex(self,predict: string) -> string:
        predict = predict.replace('N', '').strip().upper()
        return predict
    def pathMRegex(self,predict: string) -> string:
        predict = predict.replace('M', '').strip().upper()
        if len(predict) == 1:
            predict = predict.replace('X', 'B').strip()
            predict = predict.replace('0', 'B').strip() 
        return predict