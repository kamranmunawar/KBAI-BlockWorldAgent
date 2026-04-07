class BlockWorldAgent:
    def __init__(self):
        pass

    def solve(self, initial_arrangement, goal_arrangement):
        stacks = [list(s) for s in initial_arrangement]
        moves = []

        goal_support = self.build_goal_support(goal_arrangement)
        blocks = list(goal_support.keys())

        def find_block(b):
            for si, st in enumerate(stacks):
                for hi, blk in enumerate(st):
                    if blk == b:
                        return si, hi
            return None, None

        def assert_found(b):
            si, hi = find_block(b)
            return si, hi

        def current_support(b):
            si, hi = assert_found(b)
            return "Table" if hi == 0 else stacks[si][hi - 1]

        def is_clear(b):
            si, hi = assert_found(b)
            return hi == len(stacks[si]) - 1

        def top_block(si):
            return stacks[si][-1]

        def remove_empty_stack(si):
            if len(stacks[si]) == 0:
                stacks.pop(si)

        def move_clear_to_table(b):
            si, hi = assert_found(b)

            if len(stacks[si]) == 1:
                return

            stacks[si].pop()
            remove_empty_stack(si)
            stacks.append([b])
            moves.append((b, "Table"))

        def move_clear_onto(b, dest):
            if current_support(b) == dest:
                return

            b_si, b_hi = assert_found(b)
            d_si, d_hi = assert_found(dest)

            stacks[b_si].pop()
            removed_source_stack = False
            if len(stacks[b_si]) == 0:
                stacks.pop(b_si)
                removed_source_stack = True

            if removed_source_stack:
                d_si, d_hi = assert_found(dest)

            stacks[d_si].append(b)
            moves.append((b, dest))


        def compute_protected():
            protected = set()
            changed = True
            while changed:
                changed = False
                for b, sup in goal_support.items():
                    if b in protected:
                        continue
                    if current_support(b) != sup:
                        continue
                    if sup == "Table" or sup in protected:
                        protected.add(b)
                        changed = True
            return protected


        def can_place_directly(t, protected):
            sup = goal_support[t]
            if sup == "Table":
                return True
            if sup in protected and is_clear(sup):
                return True
            return False

        def place_directly_or_table(t, protected):
            sup = goal_support[t]
            if current_support(t) == sup:
                return

            if sup == "Table":
                move_clear_to_table(t)
            else:
                if not is_clear(sup):
                    move_clear_to_table(t)
                else:
                    move_clear_onto(t, sup)

        def clear_above(target, protected):

            si, hi = assert_found(target)
            while hi < len(stacks[si]) - 1:
                t = top_block(si)
                if t in protected:
                    protected.remove(t)
                if can_place_directly(t, protected):
                    place_directly_or_table(t, protected)
                else:
                    move_clear_to_table(t)

                si, hi = assert_found(target)

        def clear_dest(dest, protected):
            if dest == "Table":
                return
            clear_above(dest, protected)


        def achieve_on(b):

            protected = compute_protected()
            target_sup = goal_support[b]

            if current_support(b) == target_sup:
                return

            clear_above(b, protected)

            if target_sup != "Table":
                clear_dest(target_sup, protected)
                move_clear_onto(b, target_sup)
            else:
                move_clear_to_table(b)

        while True:
            done = True
            for b in blocks:
                if current_support(b) != goal_support[b]:
                    done = False
                    achieve_on(b)
                    break
            if done:
                break

        return moves

    def build_goal_support(self, goal_arrangement):
        goal_support = {}
        for stack in goal_arrangement:
            if not stack:
                continue
            goal_support[stack[0]] = "Table"
            for i in range(1, len(stack)):
                goal_support[stack[i]] = stack[i - 1]
        return goal_support
