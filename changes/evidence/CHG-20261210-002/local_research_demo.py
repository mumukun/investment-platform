"""Seed an isolated PostgreSQL demo schema with synthetic entry, calendar and bar facts."""
import os
from datetime import date, datetime, timedelta
from time import perf_counter
from urllib.parse import urlsplit

from psycopg.types.json import Jsonb
from stock_analyzer import local_db, selection_research, simulation_entry, short_five_day

db = os.environ["MARKET_DATA_TEST_DATABASE_URL"]
assert urlsplit(db).hostname == "127.0.0.1"
assert os.environ["STOCK_ANALYZER_DB_SCHEMA"] == "selection_research_demo"
start = date(2026, 12, 3)
days = [(start + timedelta(days=i)).isoformat() for i in range(29)
        if (start + timedelta(days=i)).weekday() < 5]
strategies = {"short": ["平台突破", "均线承接"], "swing": ["低位蓄势","趋势通道"],
              "stage-high": ["盘中突破", "突破后回踩"], "low-stability": ["二次探低转强", "收盘确认计划"],
              "rebound": ["收盘确认","延续确认"]}
def clock(day, hour=16):
    return datetime.fromisoformat(f"{day}T{hour}:00:00+08:00")
def price(i,d):
    return round(12+i*.01 + ((i%9)-4)*d*.018 + ((i+d)%7)*.015, 2)
codes = [str(600000+i) for i in range(300)]
with local_db.connect(db) as conn:
    conn.execute("INSERT INTO swing_reference(kind,observed_at,payload) VALUES('calendar',%s,%s)",
                 (clock(days[0],10),Jsonb({"dates":days})))
    with conn.cursor() as cur:
        cur.executemany("""INSERT INTO swing_daily_bar(trade_date,code,close,amount,volume,adjusted_close,source)
            VALUES(%s,%s,%s,5000000,40000,%s,'synthetic')""",
            [(day,code,price(i,d),price(i,d)/2) for i,code in enumerate(codes) for d,day in enumerate(days)])
        cur.executemany("""INSERT INTO security_trade_rule(trade_date,code,limit_down_price,updated_at)
            VALUES(%s,%s,3,%s)""", [(day,code,clock(day).isoformat()) for code in codes for day in days])
        cur.executemany("""INSERT INTO swing_daily_validation(code,validated_as_of,content_hash,source,verified_dates,checked_at)
            VALUES(%s,%s,%s,'synthetic',%s,%s)""",
            [(code,day,day,days[:d+1],clock(day)) for code in codes if code!=codes[-2] for d,day in enumerate(days)])
    for m,(strategy,paths) in enumerate(strategies.items()):
        for d,day in enumerate(days[:6]):
            items=[{"code":code,"name":f"合成标的 {i+1:03}","score":None if i%17==0 else 55+(i+d)%45,
                    "pattern":paths[i%2],"reason":"合成冻结证据","rules_version":"demo-v1"}
                   for i,code in enumerate(codes)]
            for i,item in enumerate(items):
                if strategy in {"stage-high","low-stability"}:
                    item["period"] = 20 if i%3 else 60
                if strategy == "rebound":
                    item["candle_patterns"] = [["doji"], ["lower"], ["doji","upper"], []][i%4]
            def resolve(item):
                i=int(item["code"])-600000
                if (i+m)%19==0:return {"status":"ineligible","reason":"合成禁买"}
                if (i+m)%23==0:return None
                return {"entry_price":round(price(i,d)*(1+.001*m),2), "entry_source":"synthetic_close"}
            batch,_=simulation_entry.reconcile(strategy,day,None,items,resolve,generation="demo-"+day,
                                               frozen_at=clock(day).isoformat())
            batch["candidate_count"]=420
            simulation_entry.save(conn,batch,clock(day),None)
    conn.execute("ANALYZE swing_daily_bar")
    conn.execute("ANALYZE swing_daily_validation")

for strategy in strategies:
    short_five_day.refresh(db,at=clock(days[4]),strategy=strategy)
    short_five_day.refresh(db,at=clock(days[-1]),strategy=strategy)
elapsed=[]
for _ in range(3):
    before=None
    count=effective=0
    t=perf_counter()
    while True:
        page=selection_research.read(db,"short",entry_from=start,as_of=date.fromisoformat(days[-1]),
                                     before=before,now=clock(days[-1]))
        rows=[r for b in page["batches"] for r in b["rows"]]
        count+=len(rows)
        effective+=sum(r["status"]=="booked" and isinstance(r["values"][9],float) for r in rows)
        if not page["next_before"]:break
        before=date.fromisoformat(page["next_before"])
    elapsed.append(round(perf_counter()-t,3))
print({"records":count, "valid_T10":effective, "seconds":elapsed})
