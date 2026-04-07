import heapq
class BlockWorldAgent:
    def __init__(self):
        #If you want to do any initial processing, add it here.
        pass

    def solve(self, initial_arrangement, goal_arrangement):
        stacks = [list(s) for s in initial_arrangement]
        moves = []

        # goal_support[X] = Y or "Table"
        goal_support = {}
        for g in goal_arrangement:
            goal_support[g[0]] = "Table"
            for i in range(1, len(g)):
                goal_support[g[i]] = g[i - 1]

        def find_block(b):
            for si, st in enumerate(stacks):
                for hi, blk in enumerate(st):
                    if blk == b:
                        return si, hi
            return None, None

        def assert_found(b):
            si, hi = find_block(b)
            if si is None:
                raise RuntimeError(f"Block {b} not found. stacks={stacks}")
            return si, hi

        def is_clear(b):
            si, hi = assert_found(b)
            return hi == len(stacks[si]) - 1

        def current_support(b):
            si, hi = assert_found(b)
            return "Table" if hi == 0 else stacks[si][hi - 1]

        def top_of_stack(si):
            return stacks[si][-1]

        def move_clear_to_table(b):
            si, hi = assert_found(b)
            if hi != len(stacks[si]) - 1:
                raise RuntimeError(f"Tried to move non-clear block {b}")

            # no-op if already alone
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

            if b_hi != len(stacks[b_si]) - 1:
                raise RuntimeError(f"Tried to move non-clear block {b}")
            if d_hi != len(stacks[d_si]) - 1:
                raise RuntimeError(f"Tried to place onto non-clear block {dest}")

            stacks[b_si].pop()
            removed = False
            if len(stacks[b_si]) == 0:
                stacks.pop(b_si)
                removed = True

            # indices may shift if we removed the source stack
            if removed:
                d_si, d_hi = assert_found(dest)

            stacks[d_si].append(b)
            moves.append((b, dest))

        # --- Identify blocks already correct in a correct chain (do not disturb)
        def compute_good():
            good = set()

            # A block is "good" if it's on its goal support, and that support is also good (or Table)
            changed = True
            while changed:
                changed = False
                for b, sup in goal_support.items():
                    if b in good:
                        continue
                    if current_support(b) != sup:
                        continue
                    if sup == "Table" or sup in good:
                        good.add(b)
                        changed = True
            return good

        # Clear everything above b by moving top blocks to table
        def clear_above(b, protected):
            si, hi = assert_found(b)
            while hi < len(stacks[si]) - 1:
                t = top_of_stack(si)        # guaranteed clear
                if t in protected:
                    # If a protected block is above b, we must temporarily unprotect it.
                    protected.remove(t)
                move_clear_to_table(t)
                si, hi = assert_found(b)

        # Make sure dest block is clear (if not table)
        def clear_dest(dest, protected):
            if dest == "Table":
                return
            clear_above(dest, protected)

        # Place one block onto its goal support, with minimal disruption
        def achieve_on(b, protected):
            target = goal_support[b]

            # If already correct, done.
            if current_support(b) == target:
                return

            # Don’t disturb protected structure unless needed
            clear_above(b, protected)

            if target != "Table":
                # Ensure target stays correct and is clear
                clear_dest(target, protected)

                # Now we can place b directly
                move_clear_onto(b, target)
            else:
                move_clear_to_table(b)

        # Main Means–Ends loop:
        # repeatedly fix any block that is not on its goal support,
        # while keeping already-correct chains protected.
        all_blocks = list(goal_support.keys())

        # Keep trying until stable
        while True:
            protected = compute_good()
            progressed = False

            for b in all_blocks:
                if current_support(b) != goal_support[b]:
                    achieve_on(b, protected)
                    progressed = True
                    break  # recompute protected after any change

            if not progressed:
                break

        return moves