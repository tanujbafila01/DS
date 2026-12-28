class Solution:
    def findLHS(self, nums: list[int]) -> int:
        max_count = 0
        left = 0
        count = 0
        right = 1
        nums.sort()
        while right<len(nums):
            
            if nums[right]-nums[left]==1:
                right += 1
                count = right-left
            elif nums[right]==nums[left]:
                right += 1
            else:
                while left<right and nums[right]-nums[left]>1:
                    left += 1
            # count = right-left
            max_count = max(max_count, count)
        return max_count