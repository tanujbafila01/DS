class Solution:
    def dailyTemperatures(self, temperatures: list[int]) -> list[int]:
        res = [0]*len(temperatures)
        stack = []

        for i in range(len(temperatures)):
            while stack and temperatures[i]>temperatures[stack[-1]]:
                idx = stack.pop()
                res[idx] = i-idx
            stack.append(i)

        # at the end of the for loop, if the stack still has some values, that means there's no higher temperature than those and we already set it to 0 while initiating res
        return res