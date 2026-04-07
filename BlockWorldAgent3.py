
import heapq
class BlockWorldAgent:
    def __init__(self):
        #If you want to do any initial processing, add it here.
        pass

    def solve(self, initial_arrangement, goal_arrangement):

        start = self.canonicalize(self.to_state(initial_arrangement))
        goal = self.canonicalize(self.to_state(goal_arrangement))

        #print(start)
        #print(goal)

        if start == goal:
            return []

        goal_on = self.on_map(goal)

        frontier = []
        tie = 0

        g_cost = {start: 0}
        parent = {start: (None, None)}


        h0 = self.heuristic(start, goal_on)
        heapq.heappush(frontier, (h0, 0, tie, start))

        while frontier:
            f, g, _, cur = heapq.heappop(frontier)
            #print(cur)

            if g != g_cost.get(cur, float("inf")):
                continue
            #print (parent)
            if cur == goal:
                return self.reconstruct(parent, cur)



            for move, nxt in self.successors(cur):
                ng = g + 1
                if ng < g_cost.get(nxt, float("inf")):
                    g_cost[nxt] = ng
                    parent[nxt] = (cur, move)
                    tie += 1
                    hn = self.heuristic(nxt, goal_on)
                    heapq.heappush(frontier, (ng + hn, ng, tie, nxt))

        return []


    def on_map(self, state):

        on = {}
        for stack in state:
            if not stack:
                continue
            on[stack[0]] = "Table"
            for i in range(1, len(stack)):
                on[stack[i]] = stack[i - 1]
        return on

    def clear_set(self, state):

        clear = set()
        for stack in state:
            if stack:
                clear.add(stack[-1])
        return clear


    def successors(self, state):

        stacks = list(state)
        tops = [(i, s[-1]) for i, s in enumerate(stacks) if s]

        for i, top_block in tops:
            if len(stacks[i]) > 1:
                nxt = self.move_to_table(stacks, i)
                yield (top_block, "Table"), nxt

            for j, dest_top in tops:
                if i == j:
                    continue
                nxt = self.move_onto(stacks, i, j)
                yield (top_block, dest_top), nxt

    def move_to_table(self, stacks, i):

        src = stacks[i]
        x = src[-1]
        new_src = src[:-1]

        new_stacks = list(stacks)
        new_stacks[i] = new_src

        if len(new_stacks[i]) == 0:
            new_stacks.pop(i)

        new_stacks.append((x,))
        return self.canonicalize(tuple(new_stacks))

    def move_onto(self, stacks, i, j):

        src = stacks[i]
        dst = stacks[j]
        x = src[-1]

        new_src = src[:-1]
        new_dst = dst + (x,)

        new_stacks = list(stacks)
        new_stacks[i] = new_src
        new_stacks[j] = new_dst

        if len(new_stacks[i]) == 0:
            new_stacks.pop(i)

        return self.canonicalize(tuple(new_stacks))

    def heuristic(self, state, goal_on):

        cur_on = self.on_map(state)
        mismatches = 0
        for b, support in goal_on.items():
            if cur_on.get(b) != support:
                mismatches += 1
        return mismatches


    def to_state(self, arrangement):

        return tuple(tuple(stack) for stack in arrangement)

    def canonicalize(self, state):

        stacks = [tuple(s) for s in state if len(s) > 0]
        stacks.sort()
        return tuple(stacks)

    def reconstruct(self, parent, goal_state):
        moves = []
        cur = goal_state
        while True:
            prev, mv = parent[cur]
            if prev is None:
                break
            moves.append(mv)
            cur = prev
        moves.reverse()
        return moves