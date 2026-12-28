class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:

        left = 0
        freq_map = {}
        count = 0
        for i in range(len(s)):
            freq_map[s[i]] = freq_map.get(s[i], 0) + 1

            while freq_map[s[i]]>1:
                freq_map[s[left]] -= 1
                left += 1
            count = max(count, i-left+1)
        return count
        