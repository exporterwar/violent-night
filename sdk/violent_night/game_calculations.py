"""VIOLENT NIGHT cluster calculation hooks.

The SDK's evaluator owns cluster metadata and symbol explosion flags. This
adapter supplies the persistent freegame multiplier while retaining the
canonical event and force-key shape expected by the Math SDK.
"""
from src.calculations.cluster import Cluster
from src.executables.executables import Executables


class GameCalculations(Executables):
    def get_clusters_update_wins(self):
        clusters = Cluster.get_clusters(self.board, "wild")
        return_data = {"totalWin": 0, "wins": []}
        multiplier = self.global_multiplier
        if self.gametype == self.config.freegame_type:
            multiplier = getattr(self, "bonus_multiplier", 2)

        self.board, return_data, total_win = Cluster.evaluate_clusters(
            config=self.config,
            board=self.board,
            clusters=clusters,
            global_multiplier=multiplier,
            return_data=return_data,
        )
        return_data["totalWin"] = total_win
        self.win_data = return_data

        # SDK records require meta.globalMult and meta.clusterMult.
        Cluster.record_cluster_wins(self)
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        self.win_manager.tumble_win = self.win_data["totalWin"]
