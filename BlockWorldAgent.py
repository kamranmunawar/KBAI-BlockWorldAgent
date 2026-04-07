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

        def move_clear_to_table(b):
            si, hi = assert_found(b)

            if len(stacks[si]) == 1:
                return

            stacks[si].pop()
            if len(stacks[si]) == 0:
                stacks.pop(si)

            stacks.append([b])
            moves.append((b, "Table"))

        def move_clear_onto(b, dest):
            if current_support(b) == dest:
                return

            b_si, b_hi = assert_found(b)
            d_si, d_hi = assert_found(dest)

            stacks[b_si].pop()
            removed = False
            if len(stacks[b_si]) == 0:
                stacks.pop(b_si)
                removed = True

            if removed:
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

        def can_place_now(b, protected):
            if not is_clear(b):
                return False
            sup = goal_support[b]

            if current_support(b) == sup:
                return False

            if sup == "Table":
                return True

            return (sup in protected) and is_clear(sup)

        def do_place_now(b, protected):
            sup = goal_support[b]
            if sup == "Table":
                move_clear_to_table(b)
            else:
                move_clear_onto(b, sup)

        def try_productive_move():

            protected = compute_protected()

            for b in blocks:
                if not is_clear(b):
                    continue
                sup = goal_support[b]
                if sup != "Table" and can_place_now(b, protected):
                    do_place_now(b, protected)
                    return True

            for b in blocks:
                if can_place_now(b, protected):
                    do_place_now(b, protected)
                    return True

            return False

        def clear_above(target):

            si, hi = assert_found(target)
            while hi < len(stacks[si]) - 1:
                t = top_block(si)

                protected = compute_protected()
                if can_place_now(t, protected):
                    do_place_now(t, protected)
                else:
                    progressed = try_productive_move()
                    if progressed:
                        si, hi = assert_found(target)
                        continue

                    move_clear_to_table(t)

                si, hi = assert_found(target)

        def clear_dest(dest):
            if dest == "Table":
                return
            clear_above(dest)

        def achieve_on(b):
            sup = goal_support[b]
            if current_support(b) == sup:
                return

            clear_above(b)
            if sup != "Table":
                clear_dest(sup)
                move_clear_onto(b, sup)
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
