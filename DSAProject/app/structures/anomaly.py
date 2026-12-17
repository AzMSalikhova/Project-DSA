from sklearn.ensemble import IsolationForest

class AnomalyDetector:
    def __init__(self, df):
        self.df = df
        self.model = IsolationForest(
            n_estimators=100,
            max_samples=256,
            contamination=0.01,
            random_state=42,
        )
        self.top_anomalies = []
        self._fit_and_find()

    @staticmethod
    def _iqr_mask(values):
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1
        return (values < q1 - 1.5 * iqr) | (values > q3 + 1.5 * iqr)

    def _fit_and_find(self):
        features = ["departure_delay_min", "ticket_revenue_usd", "passenger_count"]
        X = self.df[features].dropna()
        df_res = self.df.loc[X.index].copy()

        self.model.fit(X)
        df_res["anomaly_score"] = -self.model.score_samples(X)

        df_res["iqr_delay"] = self._iqr_mask(df_res["departure_delay_min"])
        df_res["iqr_revenue"] = self._iqr_mask(df_res["ticket_revenue_usd"])
        df_res["iqr_passengers"] = self._iqr_mask(df_res["passenger_count"])
        df_res["iqr_flag"] = (
            df_res["iqr_delay"]
            | df_res["iqr_revenue"]
            | df_res["iqr_passengers"]
        )

        top10 = df_res.sort_values("anomaly_score", ascending=False).head(10)
        self.top_anomalies = top10.to_dict("records")