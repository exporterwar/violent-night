"""VIOLENT NIGHT cluster calculation hooks.

Cluster discovery and simultaneous symbol removal remain owned by the pinned
Math SDK. Freegame payouts are then settled in approved per-connection order.
"""
from src.calculations.cluster import Cluster
from src.executables.executables import Executables


class GameCalculations(Executables):
    def get_clusters_update_wins(self):
        clusters = Cluster.get_clusters(self.board, "wild")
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
