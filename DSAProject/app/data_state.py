import pandas as pd
from app.database import engine
from app.structures import (
    MyHashMap,
    SegmentTree,
    BinarySearch,
    BinaryHeap,
    Bootstrap,
    LSHIndex,
    PageRank,
)


hash_map = MyHashMap()
st = None
bs = None
flight_queue = BinaryHeap()
flights_df = None
bootstrap = None
lsh = None
top_airports = []


def load_structures():
    global st, bs, bootstrap, lsh, flights_df, top_airports
    if len(hash_map) > 0: return

    print("Загрузка алгоритмов...")
    df = pd.read_sql("SELECT * FROM flights", con=engine)
    flights_df = df

    delays = df["departure_delay_min"].tolist()
    revenues = df["ticket_revenue_usd"].tolist()
    routes = list(zip(df["origin_airport"], df["destination_airport"]))

    for index, row in df.iterrows():
        d = row.to_dict()
        d["row_index"] = index
        hash_map.put(d["flight_id"], d)
        if d["departure_delay_min"] > 100:
            flight_queue.insert(d["flight_id"], d["departure_delay_min"])

    st = SegmentTree(delays)
    bs = BinarySearch(delays)
    bootstrap = Bootstrap(revenues)

    pagerank = PageRank(routes)
    top_airports = pagerank.get_top(5)

    profiles = {}
    for airline, dest in zip(df["airline"], df["destination_airport"]):
        profiles.setdefault(airline, set()).add(dest)

    lsh = LSHIndex(profiles)

    print("Все алгоритмы загружены!")