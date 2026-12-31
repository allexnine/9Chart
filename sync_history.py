import time, datetime, app

SYMBOLS = [
    'BYBIT:BTCUSDT','BYBIT:ETHUSDT','BYBIT:BNBUSDT','BYBIT:SOLUSDT','BYBIT:XRPUSDT','BYBIT:TRXUSDT','BYBIT:DOGEUSDT','BYBIT:XVSUSDT','BYBIT:ALGOUSDT','BYBIT:LTCUSDT','BYBIT:LINKUSDT','BYBIT:DOTUSDT','BYBIT:OPUSDT','BYBIT:ADAUSDT','BYBIT:TONUSDT','BYBIT:RAYUSDT','BYBIT:BCHUSDT','BYBIT:AVAXUSDT','BYBIT:LDOUSDT','BYBIT:INJUSDT',
    'BINANCE:BTCUSDT','BINANCE:ETHUSDT','BINANCE:SOLUSDT','BINANCE:XRPUSDT','BINANCE:LTCUSDT',
    'COINBASE:BTC-USD','COINBASE:ETH-USD','COINBASE:LTC-USD','COINBASE:XRP-USD','COINBASE:SOL-USD','COINBASE:ADA-USD','COINBASE:DOGE-USD','COINBASE:LINK-USD','COINBASE:AVAX-USD','COINBASE:DOT-USD',
    'MOEX:IMOEX','MOEX:SBER','MOEX:GAZP','MOEX:LKOH','MOEX:MGNT','MOEX:RTKM','MOEX:FLOT','MOEX:MOEX','MOEX:VKCO','MOEX:POSI','MOEX:ENPG','MOEX:SIBN','MOEX:FESH','MOEX:NVTK','MOEX:T','MOEX:TCSG','MOEX:NLMK','MOEX:CHMF','MOEX:YDEX','MOEX:RNFT','MOEX:AFKS','MOEX:SPBE','MOEX:OZON','MOEX:GMKN','MOEX:X5','MOEX:ABIO','MOEX:AFLT','MOEX:MTLR','MOEX:ALRS','MOEX:VTBR','MOEX:ROSN','MOEX:TATN','MOEX:TATNP','MOEX:SBERP','MOEX:SNGS','MOEX:SNGSP','MOEX:PLZL','MOEX:PHOR','MOEX:RUAL','MOEX:MAGN','MOEX:IRAO','MOEX:FEES','MOEX:HYDR','MOEX:PIKK','MOEX:SMLT','MOEX:LSRG','MOEX:TRNFP','MOEX:BANEP','MOEX:MTSS','MOEX:CBOM','MOEX:BSPB','MOEX:SVCB','MOEX:LEAS','MOEX:HEAD','MOEX:ASTR','MOEX:DIAS','MOEX:SOFL','MOEX:WUSH','MOEX:BELU','MOEX:AQUA','MOEX:MDMG','MOEX:GEMC','MOEX:MVID','MOEX:LENT','MOEX:RENI','MOEX:UPRO','MOEX:MSNG','MOEX:OGKB','MOEX:RASP','MOEX:MTLRP','MOEX:SELG','MOEX:UGLD','MOEX:NMTP','MOEX:NKNC','MOEX:NKNCP','MOEX:ELFV','MOEX:MRKP','MOEX:MRKC','MOEX:MRKV','MOEX:MRKU','MOEX:LSNGP','MOEX:UNAC'
]
TFS = [('1', 20000), ('5', 315000), ('15', 175000), ('60', 40000), ('1D', 9800)]

def sync_one(sym_full, res, limit_bars):
    ex, sym = sym_full.split(':')
    sec = 86400 if res == '1D' else int(res) * 60
    now = int(time.time())
    target_tf = now - limit_bars * sec
    mn, mx = app.db_bounds(f'{ex}:{sym}:{res}')
    if mn is not None and mn <= target_tf + sec * 5:
        print(f'  [OK] {sym_full} ({res}): already cached')
        return
    print(f'  [..] {sym_full} ({res}): loading ~{limit_bars} bars...')
    try:
        app.req_json('127.0.0.1', '/udf/history', {'symbol': sym_full, 'resolution': res, 'from': target_tf, 'to': now})
    except Exception:
        pass
def fetch_and_save(sym_full, res, limit_bars):
    ex, sym = sym_full.split(':')
    sec = 86400 if res == '1D' else int(res) * 60
    now = int(time.time())
    tf = now - limit_bars * sec
    hk = f'{ex}:{sym}:{res}'
    mn, _ = app.db_bounds(hk)
    if mn is not None and mn <= tf + sec * 10:
        print(f'[SKIP] {hk} already full')
        return
    cfg = app.load_cfg(); b = cfg.get('broker','MOEX_ISS'); tk = cfg.get('token','').strip()
    rows = []
    if ex == 'BYBIT':
        iv = 'D' if res == '1D' else res; ce = now * 1000
        for _ in range(25):
            lst = app.req_json('api.'+'bybit.com','/v5/market/kline',{'category':'spot','symbol':sym,'interval':iv,'start':tf*1000,'end':ce,'limit':1000})['result']['list']
            if not lst: break
            for r in lst: rows.append((int(int(r[0])/1000),float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[5])))
            ce = int(lst[-1][0]) - 1
            if ce <= tf * 1000 or len(lst) < 1000: break
    elif ex == 'COINBASE':
        gm = {'1':60,'5':300,'15':900,'60':3600,'1D':86400}; gr = gm[res]; ce = now
        for _ in range(70):
            cs = max(tf, ce - 300 * gr)
            d1, d2 = datetime.datetime.fromtimestamp(cs,datetime.timezone.utc).isoformat(), datetime.datetime.fromtimestamp(ce,datetime.timezone.utc).isoformat()
            try: lst = app.req_json('api.exchange.'+'coinbase.com', f'/products/{sym}/candles', {'granularity':gr,'start':d1,'end':d2})
            except: break
            if not lst or not isinstance(lst, list): break
            for r in lst: rows.append((int(r[0]),float(r[3]),float(r[2]),float(r[1]),float(r[4]),float(r[5])))
            ce = cs - gr
            if ce <= tf: break
    elif ex == 'BINANCE':
        bm = {'1':'1m','5':'5m','15':'15m','60':'1h','1D':'1d'}; ce = now * 1000
        for _ in range(25):
            lst = app.req_json('api.'+'binance.com','/api/v3/klines',{'symbol':sym,'interval':bm[res],'endTime':ce,'limit':1000})
            if not lst: break
            for r in lst: rows.append((int(int(r[0])/1000),float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[5])))
            ce = int(lst[0][0]) - 1
            if ce <= tf * 1000 or len(lst) < 1000: break
    elif b == 'FINAM' and tk:
        jwt = app.get_jwt(cfg); tfm = {'1':'TIME_FRAME_M1','5':'TIME_FRAME_M5','15':'TIME_FRAME_M15','60':'TIME_FRAME_H1','1D':'TIME_FRAME_D'}
        step = 86400*265 if res=='1D' else (86400*14 if res=='60' else (86400*5 if res=='15' else (86400*3 if res=='5' else 43200)))
        cf = tf
        while cf < now and jwt:
            ct = min(now, cf + step)
            try:
                d = app.req_json('api.'+'finam.ru',f'/v1/instruments/{sym}@MISX/bars',{'timeframe':tfm[res],'interval.start_time':datetime.datetime.fromtimestamp(cf,datetime.timezone.utc).isoformat().replace('+00:00','Z'),'interval.end_time':datetime.datetime.fromtimestamp(ct,datetime.timezone.utc).isoformat().replace('+00:00','Z')},headers={'Authorization':jwt})
                for r in d.get('bars',[]): rows.append((int(datetime.datetime.fromisoformat(r['timestamp'].replace('Z','+00:00')).timestamp()),float(r['open']['value']),float(r['high']['value']),float(r['low']['value']),float(r['close']['value']),int(float(r.get('volume',{}).get('value',0)))))
            except: pass
            cf = ct + 1
    if ex == 'MOEX' and (res == '1D' or not rows):
        iv = {'1':'1','5':'1','15':'10','60':'60','1D':'24'}[res]
        d1 = datetime.datetime.fromtimestamp(tf, app.MSK).strftime('%Y-%m-%d')
        d2 = datetime.datetime.fromtimestamp(now, app.MSK).strftime('%Y-%m-%d')
        bds = ([('engines/stock/markets/shares/boards/EQBR',d1,min(d2,'2013-09-02'))] if d1<='2013-09-02' else []) + ([('engines/stock/markets/shares/boards/TQBR',max(d1,'2013-03-25'),d2)] if d2>='2013-03-25' else [])
        mrows = []
        for ep,bd1,bd2 in bds:
            st = 0
            for _ in range(50):
                try: ch = app.req_json('iss.'+'moex.com',f'/iss/{ep}/securities/{sym}/candles.json',{'interval':iv,'from':bd1,'till':bd2,'start':st,'iss.meta':'off'})['candles']['data']
                except Exception: break
                if not ch: break
                for r in ch:
                    dt = datetime.datetime.strptime(r[6], '%Y-%m-%d %H:%M:%S').replace(tzinfo=app.MSK)
                    mrows.append((int(dt.timestamp()),r[0],r[2],r[3],r[1],r[5]))
                if len(ch) < 500: break
                st += 500
        rows = mrows + rows
    if rows:
        if res == '1D': rows = [(int(datetime.datetime.fromtimestamp(x[0],app.MSK).replace(hour=0,minute=0,second=0,microsecond=0).timestamp()),)+x[1:] for x in rows]
        rows = sorted({x[0]:x for x in rows}.values())
        app.db_put(hk, rows)
        print(f'[SAVED] {hk}: {len(rows)} bars')

if __name__ == '__main__':
    for s in SYMBOLS:
        for r, lim in TFS:
            if r=="5" and s not in ("MOEX:IMOEX","MOEX:SBER","MOEX:GAZP","MOEX:LKOH","MOEX:ROSN","MOEX:TATN","MOEX:NVTK","MOEX:GMKN","MOEX:YDEX","MOEX:T","MOEX:VTBR","MOEX:PLZL","MOEX:SNGS","MOEX:OZON","MOEX:MOEX") and not s.startswith(("BYBIT:","BINANCE:","COINBASE:")): continue
            try: fetch_and_save(s, r, lim)
            except Exception as e: print(f'[ERR] {s} {r}: {e}')
    print('ALL HISTORY SYNCED!')
