"""VIOLENT NIGHT cluster calculation hooks.

Cluster discovery and simultaneous symbol removal remain owned by the pinned
Math SDK. Freegame payouts are then settled in approved per-connection order.
"""
from src.calculations.cluster import Cluster
from src.executables.executables import Executables


class GameCalculations(Executables):
    def get_clusters_with_ordered_single_use_wilds(self):
        """Assign each Wild once, in configured paying-symbol order.

        The stock SDK traversal assigns Wilds according to board scan order.
        This game rule instead gives priority to the order in config.paytable.
        """
        paying_symbols = list(dict.fromkeys(symbol for _, symbol in self.config.paytable))
        used_wilds = set()
        clusters = {}

        for target in paying_symbols:
            visited = set()
            target_clusters = []
            for reel, column in enumerate(self.board):
                for row, symbol in enumerate(column):
                    start = (reel, row)
                    if symbol.name != target or start in visited:
                        continue

                    component = [start]
                    component_wilds = set()
                    visited.add(start)
                    stack = [start]
                    while stack:
                        current_reel, current_row = stack.pop()
                        neighbours = (
                            (current_reel - 1, current_row),
                            (current_reel + 1, current_row),
                            (current_reel, current_row - 1),
                            (current_reel, current_row + 1),
                        )
                        for next_reel, next_row in neighbours:
                            if not (0 <= next_reel < len(self.board)):
                                continue
                            if not (0 <= next_row < len(self.board[next_reel])):
                                continue
                            position = (next_reel, next_row)
                            if position in visited:
                                continue
                            neighbour = self.board[next_reel][next_row]
                            is_wild = neighbour.check_attribute("wild")
                            if neighbour.name != target and (not is_wild or position in used_wilds):
                                continue
                            visited.add(position)
                            if is_wild:
                                component_wilds.add(position)
                            component.append(position)
                            stack.append(position)

                    # A Wild is consumed only by a paying connection. A
                    # sub-threshold cluster cannot reserve it from later symbols.
                    if (len(component), target) in self.config.paytable:
                        used_wilds.update(component_wilds)
                    target_clusters.append(component)

            if target_clusters:
                clusters[target] = target_clusters

        return clusters

    def get_clusters_update_wins(self):
        clusters = self.get_clusters_with_ordered_single_use_wilds()
        return_data = {"totalWin": 0, "wins": []}
        in_freegame = self.gametype == self.config.freegame_type
        # Evaluate raw connection values first. The SDK marks every winning
        # position for explosion in this single pass, preserving simultaneous
        # removal even though payout progression is ordered afterwards.
        self.board, return_data, total_win = Cluster.evaluate_clusters(
            config=self.config,
            board=self.board,
            clusters=clusters,
            global_multiplier=1 if in_freegame else self.global_multiplier,
            return_data=return_data,
        )

        if in_freegame and return_data["wins"]:
            self.settle_violent_night_connections(return_data["wins"])
            total_win = sum(win["win"] for win in return_data["wins"])

        return_data["totalWin"] = total_win
        self.win_data = return_data

        # Record the final connection multiplier in SDK force-key metadata.
        Cluster.record_cluster_wins(self)
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        self.win_manager.tumble_win = self.win_data["totalWin"]
