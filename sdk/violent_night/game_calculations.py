"""VIOLENT NIGHT game-specific cluster calculation hooks."""
from src.calculations.cluster import Cluster
from src.executables.executables import Executables
from src.config.config import Config


class GameCalculations(Executables):
    """Use the SDK's canonical cluster evaluator; add project cap semantics."""

    def evaluate_violent_night_clusters(
        self,
        config: Config,
        board,
        clusters: dict,
        return_data: dict | None = None,
    ):
        if return_data is None:
            return_data = {"totalWin": 0, "wins": []}
        total = 0.0
        for symbol, symbol_clusters in clusters.items():
            for cluster in symbol_clusters:
                count = len(cluster)
                payout = config.paytable.get((count, symbol))
                if payout is None:
                    continue
                positions = [{"reel": p[0], "row": p[1]} for p in cluster]
                total += payout
                return_data["wins"].append(
                    {"symbol": symbol, "clusterSize": count, "win": payout,
                     "positions": positions, "meta": {"overlay": positions[len(positions)//2]}}
                )
                for reel, row in cluster:
                    board[reel][row].explode = True
        return_data["totalWin"] += total
        return board, return_data

    def get_clusters_update_wins(self):
        clusters = Cluster.get_clusters(self.board, "wild")
        self.board, self.win_data = self.evaluate_violent_night_clusters(
            self.config, self.board, clusters, {"totalWin": 0, "wins": []}
        )
        Cluster.record_cluster_wins(self)
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        self.win_manager.tumble_win = self.win_data["totalWin"]
