class Solution:
    def nextGreaterElement(self, nums1: list[int], nums2: list[int]) -> list[int]:
        stack = []
        val_map = {}
        res = []

        for i in range(len(nums2)):
            while stack and stack[-1]<nums2[i]:
                # the current element is greater thanthe stack's top element
                val_map[stack.pop()] = nums2[i]
            stack.append(nums2[i])
        # for each element now in stack, we don't have the next greater element
        while stack:
            val_map[stack.pop()] = -1

        for i in nums1:
            res.append(val_map[i])

        return res