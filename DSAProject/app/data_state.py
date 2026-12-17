import pandas as pd
from app.database import engine
from app.structures import (
    MyHashMap,
    SegmentTree,
    BinarySearch,
    BinaryHeap,
    PageRank,
    Bootstrap,
    LSHIndex,
    AnomalyDetector,
)

hash_map = MyHashMap()
st = None
bs = None
flight_queue = BinaryHeap()
flights_df = None
bootstrap = None
lsh = None
top_airports = []
isf = None


def load_structures():
    global st, bs, flights_df, bootstrap, lsh, top_airports, isf

    if len(hash_map) > 0:
        return

    print("Загрузка алгоритмов...")
    df = pd.read_sql("SELECT * FROM flights", con=engine)

    df.columns = [str(c).lower().replace(" ", "_") for c in df.columns]
    flights_df = df

    delays = df["departure_delay_min"].tolist()
    revenues = df["ticket_revenue_usd"].tolist()
    routes = list(zip(df["origin_airport"], df["destination_airport"]))

    for index, row in df.iterrows():
        d = row.to_dict()
        d["row_index"] = index
        hash_map.put(d["flight_id"], d)
        flight_queue.insert(d["flight_id"], d["ticket_revenue_usd"])

    st = SegmentTree(delays)
    bs = BinarySearch(delays)
    bootstrap = Bootstrap(revenues)

    pagerank = PageRank(routes, d=0.85, iterations=20)
    top_airports = pagerank.get_top(5)

    profiles = {}
    for airline, dest in zip(df["airline"], df["destination_airport"]):
        profiles.setdefault(airline, set()).add(dest)
    lsh = LSHIndex(profiles, band_size=4)

    isf = AnomalyDetector(df)

    print("Все алгоритмы загружены!")