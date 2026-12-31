import os, sys, webview, http.server, socketserver, threading, json, urllib.request, urllib.parse, datetime, time, ssl
if getattr(sys, 'frozen', False): os.chdir(os.path.dirname(sys.executable))
ctx = ssl._create_unverified_context()
import sqlite3
HDB = sqlite3.connect('history.db', check_same_thread=False)
HDB.execute('CREATE TABLE IF NOT EXISTS bars(k TEXT, t INT, o REAL, h REAL, l REAL, c REAL, v REAL, PRIMARY KEY(k, t))')
HDB.commit()
h_lock = threading.Lock()
def db_get(k, tf, tt):
    with h_lock: return HDB.execute('SELECT t,o,h,l,c,v FROM bars WHERE k=? AND t>=? AND t<=? ORDER BY t ASC', (k, tf, tt)).fetchall()
def db_put(k, rows):
    if not rows: return
    with h_lock:
        HDB.executemany('INSERT OR REPLACE INTO bars VALUES (?,?,?,?,?,?,?)', [(k, r[0], r[1], r[2], r[3], r[4], r[5]) for r in rows])
        HDB.commit()
def db_bounds(k):
    with h_lock: return HDB.execute('SELECT MIN(t), MAX(t) FROM bars WHERE k=?', (k,)).fetchone()

DB_FILE, CFG_FILE = 'charts_db.json', 'broker_config.json'
RES_LIST = ['1','2','3','4','5','6','7','8','10','12','15','20','25','30','45','60','90','120','180','240','360','480','720','1D','2D','3D','4D','5D','1W','2W','1M','2M','3M','6M','12M']
def load_cfg():
    try: return json.load(open(CFG_FILE,'r',encoding='utf-8'))
    except: return {'broker':'MOEX_ISS','token':''}
def save_cfg(c): json.dump(c, open(CFG_FILE,'w',encoding='utf-8'), ensure_ascii=False)
def load_db():
    try: return json.load(open(DB_FILE,'r',encoding='utf-8'))
    except: return {'charts':{},'templates':{}}
def save_db(d): json.dump(d, open(DB_FILE,'w',encoding='utf-8'), ensure_ascii=False)
def req_json(host, path, params=None, method='GET', headers=None, body=None, form=False):
    url = 'https://' + host + path + (('?' + urllib.parse.urlencode(params)) if params else '')
    hdrs = {'User-Agent':'Mozilla/5.0'}
    if headers: hdrs.update(headers)
    data = (urllib.parse.urlencode(body).encode() if form else json.dumps(body).encode()) if body is not None else None
    if data and 'Content-Type' not in hdrs: hdrs['Content-Type'] = 'application/x-www-form-urlencoded' if form else 'application/json'
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=20, context=ctx).read().decode())
t_cache, sym_cache, j_cache = {}, {}, {'b':'','t':'','jwt':'','exp':0}
def get_jwt(cfg):
    b, tk = cfg.get('broker','MOEX_ISS'), cfg.get('token','').strip()
    if not tk or b in ('MOEX_ISS','TINVEST'): return tk
    now = time.time()
    if j_cache['b']==b and j_cache['t']==tk and j_cache['exp']>now: return j_cache['jwt']
    try:
        if b == 'FINAM':
            r = req_json('api.'+'finam.ru', '/v1/sessions', method='POST', body={'secret':tk})
            j_cache.update({'b':b,'t':tk,'jwt':r.get('token',''),'exp':now+3600})
        elif b == 'BCS':
            r = req_json('be.'+'broker.ru', '/trade-api-keycloak/realms/tradeapi/protocol/openid-connect/token', method='POST', body={'client_id':'trade-api-read','refresh_token':tk,'grant_type':'refresh_token'}, form=True)
            j_cache.update({'b':b,'t':tk,'jwt':r.get('access_token',''),'exp':now+3600})
        return j_cache['jwt']
    except: return ''
def get_tuid(sym, ex, tk):
    k = f'{ex}:{sym}'
    if k in t_cache: return t_cache[k]
    ep = 'Futures' if ex=='FORTS' else 'Shares'
    r = req_json('invest-public-api.'+'tinkoff.ru', f'/rest/tinkoff.public.invest.api.contract.v1.InstrumentsService/{ep}', method='POST', headers={'Authorization':f'Bearer {tk}'}, body={'instrumentStatus':'INSTRUMENT_STATUS_BASE'})
    for it in r.get('instruments',[]):
        if ex=='FORTS' or it.get('classCode')=='TQBR': t_cache[f"{ex}:{it['ticker']}"] = it['uid']
    return t_cache.get(k)
def pq(q): return float(q.get('units',0)) + float(q.get('nano',0))/1e9 if q else 0.0
MSK = datetime.timezone(datetime.timedelta(hours=3))
def get_broker_last(ex, sym, cfg):
    b, tk = cfg.get('broker','MOEX_ISS'), cfg.get('token','').strip()
    if not tk: return 0.0, 0.0
    if b == 'FINAM':
        jwt = get_jwt(cfg)
        if not jwt: return 0.0, 0.0
        mic = 'RTSX' if ex == 'FORTS' else 'MISX'
        qd = req_json('api.'+'finam.ru', f'/v1/instruments/{sym}@{mic}/quotes/latest', headers={'Authorization': jwt}).get('quote', {})
        lp = float(qd.get('last', {}).get('value', 0) or qd.get('close', {}).get('value', 0))
        cl = float(qd.get('close', {}).get('value', 0))
        return lp, (round((lp - cl) / cl * 100, 2) if (lp and cl) else 0.0)
    if b == 'BCS':
        jwt = get_jwt(cfg)
        if not jwt: return 0.0, 0.0
        cb = 'SPBFUT' if ex == 'FORTS' else 'TQBR'
        d2 = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        d1 = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=12)).strftime('%Y-%m-%dT%H:%M:%SZ')
        cd = req_json('be.'+'broker.ru', '/trade-api-market-data-connector/api/v1/candles-chart', {'classCode': cb, 'ticker': sym, 'startDate': d1, 'endDate': d2, 'timeFrame': 'M1'}, headers={'Authorization': f'Bearer {jwt}'}).get('bars', [])
        if cd: return float(cd[-1]['close']), 0.0
    if b == 'TINVEST':
        uid = get_tuid(sym, ex, tk)
        if uid:
            lps = req_json('invest-public-api.'+'tinkoff.ru','/rest/tinkoff.public.invest.api.contract.v1.MarketDataService/GetLastPrices',method='POST',headers={'Authorization':f'Bearer {tk}'},body={'instrumentId':[uid]}).get('lastPrices',[])
            if lps: return pq(lps[0].get('price')), 0.0
    return 0.0, 0.0
def agg_bars(rows, t_sec):
    if not rows or not t_sec: return rows
    ag = {}
    for x in rows:
        bk = (((x[0] + 259200) // t_sec) * t_sec - 259200) if t_sec == 604800 else ((x[0] // t_sec) * t_sec)
        if bk not in ag: ag[bk] = [bk, x[1], x[2], x[3], x[4], x[5]]
        else: v = ag[bk]; v[2] = max(v[2], x[2]); v[3] = min(v[3], x[3]); v[4] = x[4]; v[5] += x[5]
    return [tuple(ag[k]) for k in sorted(ag.keys())]
bg_seen = set()
def bg_worker(sym_full):
    try:
        import sync_history
        for r, lim in [('15', 5000), ('60', 5000), ('1D', 3000)]:
            sync_history.fetch_and_save(sym_full, r, lim)
    except: pass
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, f, *a): pass
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); qs = urllib.parse.parse_qs(u.query)
        if u.path == '/api/broker':
            c = load_cfg(); tk = c.get('token','')
            self.send_json({'broker':c.get('broker','MOEX_ISS'),'has_token':bool(tk),'masked':(tk[:4]+'...'+tk[-4:]) if len(tk)>8 else ('***' if tk else '')})
        elif u.path == '/api/charts':
            db = load_db(); cid = qs.get('id',[None])[0]
            self.send_json(db['charts'].get(cid,{'content':''}) if cid else [{k:v for k,v in c.items() if k!='content'} for c in db['charts'].values()])
        elif u.path == '/api/templates':
            db = load_db(); nm = qs.get('name',[None])[0]
            self.send_json(db['templates'].get(nm,{'content':''}) if nm else [{'name':k} for k in db['templates'].keys()])
        elif u.path == '/udf/config':
            self.send_json({'supports_search':True,'supports_group_request':False,'supports_marks':False,'supports_timescale_marks':False,'supports_time':True,'exchanges':[{'value':'','name':'All','desc':''},{'value':'BYBIT','name':'Bybit','desc':'Bybit'},{'value':'BINANCE','name':'Binance','desc':'Binance'},{'value':'COINBASE','name':'Coinbase','desc':'Coinbase'},{'value':'MOEX','name':'MOEX','desc':'MOEX'},{'value':'FORTS','name':'FORTS','desc':'FORTS'}],'symbols_types':[{'name':'Все','value':''},{'name':'Акции','value':'stock'},{'name':'Фьючерсы','value':'futures'},{'name':'Криптовалюты','value':'crypto'}],'supported_resolutions':RES_LIST})
        elif u.path == '/api/quotes':
            for x in [z.strip() for z in qs.get("symbols",[""] )[0].split(",") if ":" in z]:
                if x not in bg_seen:
                    bg_seen.add(x); threading.Thread(target=bg_worker, args=(x,), daemon=True).start()
            syms = qs.get('symbols',[''])[0].split(','); out = {}; cfg = load_cfg(); b = cfg.get('broker','MOEX_ISS'); tk = cfg.get('token','').strip()
            try:
                b_map = {x['symbol']:x for x in req_json('api.'+'bybit.com','/v5/market/tickers',{'category':'spot'})['result']['list']} if any(z.startswith('BYBIT:') for z in syms) else {}
                for s in syms:
                    if s.startswith('BYBIT:') and s.split(':')[1] in b_map:
                        k = s.split(':')[1]; out[s] = {'p':float(b_map[k]['lastPrice']),'chg':round(float(b_map[k]['price24hPcnt'])*100,2)}
            except: pass
            try:
                pass
                for s in [x for x in syms if x.startswith('BINANCE:')]:
                    k = s.split(':')[1]
                    tk_d=req_json('api.'+'binance.com','/api/v3/ticker/24hr',{'symbol':k}); out[s]={'p':float(tk_d['lastPrice']),'chg':round(float(tk_d['priceChangePercent']),2)}
            except: pass
            ms = [x for x in syms if x.startswith('MOEX:') or x.startswith('FORTS:')]
            if ms and b == 'TINVEST' and tk:
                try:
                    uids = [u for u in [get_tuid(x.split(':')[1],x.split(':')[0],tk) for x in ms] if u]
                    if uids:
                        lp = req_json('invest-public-api.'+'tinkoff.ru','/rest/tinkoff.public.invest.api.contract.v1.MarketDataService/GetLastPrices',method='POST',headers={'Authorization':f'Bearer {tk}'},body={'instrumentId':uids}).get('lastPrices',[])
                        pm = {p['instrumentUid']:pq(p.get('price')) for p in lp}
                        for x in ms:
                            u = t_cache.get(x)
                            if u and u in pm: out[x] = {'p':pm[u],'chg':0}
                except: pass
            if ms and b in ("FINAM","BCS","TINVEST") and tk:
                for x in ms:
                    try:
                        ex_m, k = x.split(":"); lp, chg = get_broker_last(ex_m, k, cfg)
                        if lp: out[x] = {"p": lp, "chg": chg}
                    except: pass
            for s in [x for x in ms if x not in out]:
                try:
                    ex, k = s.split(':'); ep = 'engines/futures/markets/forts/boards/RFUD' if ex=='FORTS' else 'engines/stock/markets/shares/boards/TQBR'
                    md = req_json('iss.'+'moex.com',f'/iss/{ep}/securities/{k}.json',{'iss.only':'marketdata','iss.meta':'off'})['marketdata']['data'][0]
                    if md[12]: out[s] = {'p':md[12],'chg':md[25] or 0}
                except: pass
            self.send_json(out)
        elif u.path == '/udf/time': self.send_txt(str(int(time.time())))
        elif u.path == '/udf/symbols':
            raw = qs.get('symbol',['BYBIT:BTCUSDT'])[0].upper(); ex, sym = raw.split(':') if ':' in raw else (('BYBIT' if raw.endswith(('USDT','USDC','.P')) else 'MOEX'), raw); key = f'{ex}:{sym}'
            if key in sym_cache: self.send_json(sym_cache[key]); return
            ps = 100
            if ex == 'BINANCE':
                try:
                    fs = [f for f in req_json('api.'+'binance.com','/api/v3/exchangeInfo',{'symbol':sym})['symbols'][0]['filters'] if f['filterType']=='PRICE_FILTER']
                    if fs: ps = round(1/float(fs[0]['tickSize']))
                except: pass
            elif ex == 'BYBIT':
                try: ps = round(1/float(req_json('api.'+'bybit.com','/v5/market/instruments-info',{'category':('inverse' if sym.endswith('USD.P') else ('linear' if sym.endswith('.P') else 'spot')),'symbol':sym.replace('.P','')})['result']['list'][0]['priceFilter']['tickSize']))
                except: pass
            elif ex == 'FORTS':
                try: sec = req_json('iss.'+'moex.com',f'/iss/engines/futures/markets/forts/securities/{sym}.json',{'iss.meta':'off'})['securities']['data'][0]; ps = round(1/float(sec[14])) if sec[14] else 100
                except: pass
            ic = ex in ('BYBIT','BINANCE','COINBASE')
            meta = {'name':key,'ticker':key,'description':f'{sym} ({ex})','type':'crypto' if ic else ('futures' if ex=='FORTS' else 'stock'),'session':'24x7','has_weekly_and_monthly':True,'exchange':ex,'listed_exchange':ex,'timezone':'Europe/Moscow','minmov':1,'pricescale':ps,'has_intraday':True,'has_daily':True,'has_weekly_and_monthly':True,'supported_resolutions':RES_LIST,'data_status':'streaming'}
            sym_cache[key] = meta; self.send_json(meta)
        elif u.path == '/udf/search':
            raw_q = qs.get('query',[''])[0].upper().strip(); ef = qs.get('exchange',[''])[0].upper(); tp = qs.get('type',[''])[0].lower()
            q = raw_q.split(':', 1)[1] if ':' in raw_q else raw_q
            base_q = q.replace('USDT','').replace('USDC','').replace('.P','') if len(q) > 4 else q
            if 'bybit_all' not in sym_cache or time.time() - sym_cache.get('bybit_ts',0) > 600:
                try:
                    sp = req_json('api.'+'bybit.com','/v5/market/instruments-info',{'category':'spot'})['result']['list']
                    ln = req_json('api.'+'bybit.com','/v5/market/instruments-info',{'category':'linear'})['result']['list']
                    sym_cache['bybit_all'] = [(x['symbol'], x['baseCoin']+' / '+x['quoteCoin']+' SPOT', 'crypto') for x in sp] + [(x['symbol']+'.P', x['baseCoin']+'/'+x['quoteCoin']+' PERP', 'crypto') for x in ln if x['symbol'].endswith('USDT')]
                    sym_cache['bybit_ts'] = time.time()
                except: sym_cache.setdefault('bybit_all',[])
            if 'bin_all' not in sym_cache or time.time() - sym_cache.get('bin_ts',0) > 600:
                try:
                    sp = req_json('api.'+'binance.com','/api/v3/ticker/price')
                    ft = req_json('fapi.'+'binance.com','/fapi/v1/ticker/price')
                    sym_cache['bin_all'] = [(x['symbol'], x['symbol']+' SPOT', 'crypto') for x in sp] + [(x['symbol']+'.P', x['symbol']+' PERP', 'crypto') for x in ft]
                    sym_cache['bin_ts'] = time.time()
                except: sym_cache.setdefault('bin_all',[])
            if 'cb_all' not in sym_cache or time.time() - sym_cache.get('cb_ts',0) > 600:
                try:
                    cb = req_json('api.exchange.'+'coinbase.com','/products')
                    sym_cache['cb_all'] = [(x['id'], x.get('base_currency','')+' / '+x.get('quote_currency','')+' SPOT', 'crypto') for x in cb if x.get('status')=='online' and x.get('quote_currency') in ('USD','USDT','USDC','EUR')]
                    sym_cache['cb_ts'] = time.time()
                except: sym_cache.setdefault('cb_all',[])
            if 'moex_all' not in sym_cache or time.time() - sym_cache.get('moex_ts',0) > 600:
                try:
                    st = req_json('iss.'+'moex.com','/iss/engines/stock/markets/shares/boards/TQBR/securities.json',{'iss.only':'securities','iss.meta':'off'})['securities']['data']
                    fu = req_json('iss.'+'moex.com','/iss/engines/futures/markets/forts/boards/RFUD/securities.json',{'iss.only':'securities','iss.meta':'off'})['securities']['data']
                    sym_cache['moex_all'] = [(r[0], r[2], 'MOEX', 'stock') for r in st] + [(r[0], r[2], 'FORTS', 'futures') for r in fu]
                    sym_cache['moex_ts'] = time.time()
                except: sym_cache.setdefault('moex_all',[])
            res = []
            if tp in ('','crypto') and ef in ('','BYBIT'):
                items = sym_cache['bybit_all']
                if not q: items = [x for x in items if 'USDT' in x[0]]
                for s, desc, stp in items:
                    if not q or q in s or (base_q and base_q in s): res.append({'symbol':s,'full_name':'BYBIT:'+s,'description':desc,'exchange':'BYBIT','type':stp})
            if tp in ('','crypto') and ef in ('','BINANCE'):
                items = sym_cache['bin_all']
                if not q: items = [x for x in items if 'USDT' in x[0]]
                for s, desc, stp in items:
                    if not q or q in s or (base_q and base_q in s): res.append({'symbol':s,'full_name':'BINANCE:'+s,'description':desc,'exchange':'BINANCE','type':stp})
            if tp in ('','crypto') and ef in ('','COINBASE'):
                items = sym_cache['cb_all']
                if not q: items = [x for x in items if x[0].endswith(('-USD','-USDT'))]
                for s, desc, stp in items:
                    if not q or q in s or (base_q and base_q in s): res.append({'symbol':s,'full_name':'COINBASE:'+s,'description':desc,'exchange':'COINBASE','type':stp})
            if tp in ('','stock','futures') and ef in ('','MOEX','FORTS'):
                for s, desc, ex_m, stp in sym_cache['moex_all']:
                    if (not tp or tp == stp) and (not ef or ef == ex_m) and (not q or q in s or q in desc.upper()):
                        res.append({'symbol':s,'full_name':ex_m+':'+s,'description':desc,'exchange':ex_m,'type':stp})
            if q: res.sort(key=lambda i: (0 if i['symbol']==q else (1 if i['symbol'].startswith(q) else (2 if i['symbol'].startswith(base_q) else 3)), len(i['symbol'])))
            self.send_json(res[:100])
        elif u.path == '/udf/history':
            raw = qs.get('symbol',['BYBIT:BTCUSDT'])[0].upper(); ex, sym = raw.split(':') if ':' in raw else (('BYBIT' if raw.endswith(('USDT','USDC','.P')) else 'MOEX'), raw); res = qs.get('resolution',['60'])[0]
            tf, tt = int(qs.get('from',[0])[0]), int(qs.get('to',[int(time.time())])[0]); cfg = load_cfg(); b = cfg.get('broker','MOEX_ISS'); tk = cfg.get('token','').strip()
            bm={'1':'1','3':'3','5':'5','15':'15','30':'30','60':'60','120':'120','240':'240','360':'360','720':'720','1D':'D','D':'D','1W':'W','W':'W','1M':'M','M':'M'}
            bn={'1':'1m','3':'3m','5':'5m','15':'15m','30':'30m','60':'1h','120':'2h','240':'4h','360':'6h','480':'8h','720':'12h','1D':'1d','D':'1d','3D':'3d','1W':'1w','W':'1w','1M':'1M','M':'1M'}
            mm={'1':'1','5':'5','15':'15','60':'60','1D':'24','D':'24','1M':'31','M':'31'}
            is_d = res.endswith('D') and res[:-1].isdigit()
            if ex == 'BYBIT':
                agg_on = (res.isdigit() and res not in bm) or (is_d and res != '1D')
                br = ('1D' if is_d else ('60' if int(res)>=60 and int(res)%60==0 else ('15' if int(res)>=15 and int(res)%15==0 else ('5' if int(res)>=5 and int(res)%5==0 else '1')))) if agg_on else res
            elif ex == 'BINANCE':
                agg_on = (res.isdigit() and res not in bn) or (is_d and res not in ('1D','3D'))
                br = ('1D' if is_d else ('60' if int(res)>=60 and int(res)%60==0 else ('15' if int(res)>=15 and int(res)%15==0 else ('5' if int(res)>=5 and int(res)%5==0 else '1')))) if agg_on else res
            else:
                is_w = res.endswith('W') and (res=='W' or res[:-1].isdigit())
                is_m = res.endswith('M') and (res=='M' or res[:-1].isdigit()) and res not in ('1M','M')
                agg_on = (res.isdigit() and res not in mm) or (is_d and res != '1D') or is_w or is_m
                br = ('1D' if (is_d or is_w or is_m) else ('60' if res.isdigit() and int(res)>=60 and int(res)%60==0 else ('15' if res.isdigit() and int(res)>=15 and int(res)%15==0 else ('5' if res.isdigit() and int(res)>=5 and int(res)%5==0 else '1')))) if agg_on else res
            t_sec = ((int(res[:-1] or 1)*604800) if res.endswith('W') else ((int(res[:-1] or 1)*2592000) if res.endswith('M') else (int(res[:-1])*86400 if is_d else int(res)*60))) if agg_on else 0
            q_tf = (tf // t_sec) * t_sec if agg_on else tf
            hk = f"{ex}:{sym}:{br}"
            mn, mx = db_bounds(hk)
            fetch_tf = q_tf; fetch_tt = tt
            if mn is not None and mx is not None:
                if tt <= mx - 7200:
                    rows = db_get(hk, q_tf, tt)
                    if len(rows) >= 15:
                        if agg_on: rows = agg_bars(rows, t_sec)
                        t,o,h,l,c,v = ([x[i] for x in rows] for i in range(6))
                        self.send_json({"s":"ok","t":t,"o":o,"h":h,"l":l,"c":c,"v":v}); return
                    fetch_tt = tt + 3600
                    if br in ('5', '15') and (fetch_tt - fetch_tf) < 86400 * 30:
                        fetch_tf = fetch_tt - 86400 * 30
                else:
                    fetch_tf = max(q_tf, mx - 7200)
            try:
                rows = []
                if ex == 'COINBASE':
                    gm = {'1':60,'5':300,'15':900,'60':3600,'360':21600,'1D':86400,'D':86400}; gr = gm.get(br, 3600); ce = fetch_tt
                    for _ in range(70):
                        cs = max(fetch_tf, ce - 300 * gr)
                        d1, d2 = datetime.datetime.fromtimestamp(cs,datetime.timezone.utc).isoformat(), datetime.datetime.fromtimestamp(ce,datetime.timezone.utc).isoformat()
                        try: lst = req_json('api.exchange.'+'coinbase.com', f'/products/{sym}/candles', {'granularity':gr,'start':d1,'end':d2})
                        except: break
                        if not lst or not isinstance(lst, list): break
                        for r in lst: rows.append((int(r[0]),float(r[3]),float(r[2]),float(r[1]),float(r[4]),float(r[5])))
                        ce = cs - gr
                        if ce <= fetch_tf: break
                elif ex == 'BYBIT':
                    iv=bm.get(br,'60'); ce=fetch_tt*1000
                    for _ in range(40):
                        try: lst=req_json('api.'+'bybit.com','/v5/market/kline',{'category':('inverse' if sym.endswith('USD.P') else ('linear' if sym.endswith('.P') else 'spot')),'symbol':sym.replace('.P',''),'interval':iv,'start':fetch_tf*1000,'end':ce,'limit':1000})['result']['list']
                        except: break
                        if not lst: break
                        for r in lst: rows.append((int(int(r[0])/1000),float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[5])))
                        old=int(lst[-1][0])
                        if old<=fetch_tf*1000 or len(lst)<1000: break
                        ce=old-1
                elif ex == 'BINANCE':
                    iv=bn.get(br,'1h'); ce=fetch_tt*1000
                    for _ in range(40):
                        try: lst=req_json(('fapi.' if sym.endswith('.P') else 'api.')+'binance.com',('/fapi/v1/klines' if sym.endswith('.P') else '/api/v3/klines'),{'symbol':sym.replace('.P',''),'interval':iv,'startTime':fetch_tf*1000,'endTime':ce,'limit':1000})
                        except: break
                        if not lst: break
                        for r in lst: rows.append((int(int(r[0])/1000),float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[5])))
                        old=int(lst[0][0])
                        if old<=fetch_tf*1000 or len(lst)<1000: break
                        ce=old-1
                elif b == 'FINAM' and tk:
                    jwt = get_jwt(cfg); mic = 'RTSX' if ex=='FORTS' else 'MISX'
                    tfm = {'1':'TIME_FRAME_M1','5':'TIME_FRAME_M5','15':'TIME_FRAME_M15','30':'TIME_FRAME_M30','60':'TIME_FRAME_H1','120':'TIME_FRAME_H2','240':'TIME_FRAME_H4','1D':'TIME_FRAME_D','D':'TIME_FRAME_D','1W':'TIME_FRAME_W','W':'TIME_FRAME_W','1M':'TIME_FRAME_MN','M':'TIME_FRAME_MN'}
                    f_tf = tfm.get(br, 'TIME_FRAME_H1')
                    step = 86400*265 if br in ('1D','D','1W','W','1M','M') else (86400*30 if br in ('60','120','240') else (86400*14 if br=='15' else (86400*7 if br=='5' else 43200)))
                    cf = max(fetch_tf, fetch_tt - (86400*30 if br=='1' else (86400*1825 if br in ('5','15','60','120','240') else 86400*12000)))
                    if jwt:
                        while cf < fetch_tt:
                            ct = min(fetch_tt, cf + step)
                            try:
                                d = req_json('api.'+'finam.ru', f'/v1/instruments/{sym}@{mic}/bars', {'timeframe': f_tf, 'interval.start_time': datetime.datetime.fromtimestamp(cf,datetime.timezone.utc).isoformat().replace('+00:00','Z'), 'interval.end_time': datetime.datetime.fromtimestamp(ct,datetime.timezone.utc).isoformat().replace('+00:00','Z')}, headers={'Authorization': jwt})
                                for r in d.get('bars', []):
                                    dt = datetime.datetime.fromisoformat(r['timestamp'].replace('Z','+00:00'))
                                    rows.append((int(dt.timestamp()), float(r['open']['value']), float(r['high']['value']), float(r['low']['value']), float(r['close']['value']), int(float(r.get('volume',{}).get('value',0)))))
                            except: pass
                            cf = ct + 1
                elif b == 'TINVEST' and tk:
                    uid = get_tuid(sym, ex, tk); ivm = {'1':'CANDLE_INTERVAL_1_MIN','3':'CANDLE_INTERVAL_3_MIN','5':'CANDLE_INTERVAL_5_MIN','15':'CANDLE_INTERVAL_15_MIN','30':'CANDLE_INTERVAL_30_MIN','60':'CANDLE_INTERVAL_HOUR','120':'CANDLE_INTERVAL_2_HOUR','240':'CANDLE_INTERVAL_4_HOUR','1D':'CANDLE_INTERVAL_DAY','D':'CANDLE_INTERVAL_DAY','1W':'CANDLE_INTERVAL_WEEK','W':'CANDLE_INTERVAL_WEEK','1M':'CANDLE_INTERVAL_MONTH','M':'CANDLE_INTERVAL_MONTH'}
                    step = 86400*365 if br in ('1D','D','1W','W','1M','M') else (86400*30 if br in ('60','120','240') else 86400*5)
                    cf = fetch_tf
                    while cf < fetch_tt:
                        ct = min(fetch_tt, cf + step)
                        d = req_json('invest-public-api.'+'tinkoff.ru','/rest/tinkoff.public.invest.api.contract.v1.MarketDataService/GetCandles',method='POST',headers={'Authorization':f'Bearer {tk}'},body={'instrumentId':uid,'from':datetime.datetime.fromtimestamp(cf,datetime.timezone.utc).isoformat().replace('+00:00','Z'),'to':datetime.datetime.fromtimestamp(ct,datetime.timezone.utc).isoformat().replace('+00:00','Z'),'interval':ivm.get(br,'CANDLE_INTERVAL_HOUR')})
                        for r in d.get('candles',[]):
                            dt = datetime.datetime.fromisoformat(r['time'].replace('Z','+00:00'))
                            rows.append((int(dt.timestamp()),pq(r['open']),pq(r['high']),pq(r['low']),pq(r['close']),int(r.get('volume',0))))
                        cf = ct + 1
                if ex in ('MOEX','FORTS') and (not rows or fetch_tf < 1514764800):
                    need_m1_agg = str(br) in ('5', '15', '30')
                    iv = '1' if need_m1_agg else mm.get(br,'60')
                    iss_tf = max(fetch_tf, fetch_tt - 86400 * 21) if need_m1_agg else fetch_tf
                    d1, d2 = datetime.datetime.fromtimestamp(iss_tf, MSK).strftime('%Y-%m-%d'), datetime.datetime.fromtimestamp(fetch_tt, MSK).strftime('%Y-%m-%d')
                    bds = [('engines/futures/markets/forts/boards/RFUD',d1,d2)] if ex=='FORTS' else ([('engines/stock/markets/shares/boards/EQBR',d1,min(d2,'2013-09-02'))] if d1<='2013-09-02' else []) + ([('engines/stock/markets/shares/boards/TQBR',max(d1,'2013-03-25'),d2)] if d2>='2013-03-25' else [])
                    iss_rows = []
                    for ep,bd1,bd2 in bds:
                        st = 0
                        for _ in range(60):
                            ch = req_json('iss.'+'moex.com',f'/iss/{ep}/securities/{sym}/candles.json',{'interval':iv,'from':bd1,'till':bd2,'start':st,'iss.meta':'off'})['candles']['data']
                            if not ch: break
                            for r in ch:
                                dt = datetime.datetime.strptime(r[6], '%Y-%m-%d %H:%M:%S').replace(tzinfo=MSK)
                                iss_rows.append((int(dt.timestamp()),r[0],r[2],r[3],r[1],r[5]))
                            if len(ch) < 500: break
                            st += 500
                    if need_m1_agg and iss_rows:
                        iss_rows = agg_bars(sorted({x[0]:x for x in iss_rows}.values()), int(br)*60)
                    rows.extend(iss_rows)
                if ex=='MOEX' and str(br)=='1D': rows = [(int(datetime.datetime.fromtimestamp(x[0],MSK).replace(hour=0,minute=0,second=0,microsecond=0).timestamp()),)+tuple(x[1:]) for x in rows]
                rows = sorted({x[0]:x for x in rows}.values())
                db_put(hk, rows)
                all_r = db_get(hk, q_tf, tt)
                if not all_r and tt <= int(time.time()) - 86400:
                    with h_lock: all_r = HDB.execute('SELECT * FROM (SELECT t,o,h,l,c,v FROM bars WHERE k=? AND t<=? ORDER BY t DESC LIMIT 500) ORDER BY t ASC', (hk, tt)).fetchall()
                if agg_on and all_r: all_r = agg_bars(all_r, t_sec)
                if ex in ('MOEX','FORTS') and b in ('FINAM','BCS','TINVEST') and tk and tt >= int(time.time()) - 86400:
                    try:
                        lp, _ = get_broker_last(ex, sym, cfg)
                        if lp:
                            sec_b = 86400 if res in ('1D','D') else (604800 if res in ('1W','W') else (2592000 if res in ('1M','M') else (int(res[:-1])*86400 if is_d else (int(res)*60 if res.isdigit() else 3600))))
                            bt = int(datetime.datetime.now(MSK).replace(hour=0,minute=0,second=0,microsecond=0).timestamp()) if res in ("1D","D") else (int(time.time()) // sec_b) * sec_b
                            if all_r and all_r[-1][0] >= bt:
                                lb = list(all_r[-1]); lb[2] = max(lb[2], lp); lb[3] = min(lb[3], lp); lb[4] = lp; all_r[-1] = tuple(lb)
                            else:
                                m1=[];
                                if b=="FINAM" and sec_b<=86400:
                                    try:
                                        jw=get_jwt(cfg); mc="RTSX" if ex=="FORTS" else "MISX"; d1=req_json("api.finam.ru",f"/v1/instruments/{sym}@{mc}/bars",{"timeframe":"TIME_FRAME_M1","interval.start_time":datetime.datetime.fromtimestamp(bt,datetime.timezone.utc).isoformat().replace("+00:00","Z"),"interval.end_time":datetime.datetime.fromtimestamp(int(time.time())+60,datetime.timezone.utc).isoformat().replace("+00:00","Z")},headers={"Authorization":jw})
                                        m1=[(float(r["open"]["value"]),float(r["high"]["value"]),float(r["low"]["value"]),float(r["close"]["value"]),int(float(r.get("volume",{}).get("value",0)))) for r in d1.get("bars",[])]
                                    except: pass
                                if m1: all_r.append((bt, m1[0][0], max(max(x[1] for x in m1),lp), min(min(x[2] for x in m1),lp), lp, sum(x[4] for x in m1)))
                                else: all_r.append((bt, lp, lp, lp, lp, 1))
                    except: pass
                t,o,h,l,c,v = ([x[i] for x in all_r] for i in range(6)) if all_r else ([],[],[],[],[],[])
                self.send_json({"s":"ok" if t else "no_data","t":t,"o":o,"h":h,"l":l,"c":c,"v":v})
            except Exception as e: self.send_json({"s":"error","errmsg":str(e)})
        else: super().do_GET()
    def do_POST(self):
        u = urllib.parse.urlparse(self.path); body = json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))).decode('utf-8'))
        if u.path == '/api/broker':
            t_cache.clear(); sym_cache.clear(); j_cache.update({'b':'','t':'','jwt':'','exp':0})
            save_cfg({'broker':body.get('broker','MOEX_ISS'),'token':body.get('token','').strip()}); self.send_json({'status':'ok'}); return
        db = load_db()
        if u.path == '/api/charts': cid = str(body.get('id') or int(time.time()*1000)); body['id'] = cid; body['timestamp'] = int(time.time()); db['charts'][cid] = body; save_db(db); self.send_json({'status':'ok','id':cid})
        elif u.path == '/api/templates': db['templates'][body['name']] = body; save_db(db); self.send_json({'status':'ok'})
    def do_DELETE(self):
        u = urllib.parse.urlparse(self.path); qs = urllib.parse.parse_qs(u.query); db = load_db()
        if u.path == '/api/charts': db['charts'].pop(qs.get('id',[''])[0], None)
        elif u.path == '/api/templates': db['templates'].pop(qs.get('name',[''])[0], None)
        save_db(db); self.send_json({'status':'ok'})
    def send_json(self, obj): b = json.dumps(obj).encode('utf-8'); self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',len(b)); self.end_headers(); self.wfile.write(b)
    def send_txt(self, s): b = s.encode('utf-8'); self.send_response(200); self.send_header('Content-Type','text/plain'); self.send_header('Content-Length',len(b)); self.end_headers(); self.wfile.write(b)
if __name__ == "__main__":
    class FastHTTP(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads = True
    httpd = FastHTTP(('127.0.0.1', 0), Handler); port = httpd.server_address[1]; threading.Thread(target=httpd.serve_forever, daemon=True).start(); webview.create_window('9Chart', f'http://127.0.0.1:{port}/index.html', width=1400, height=850); webview.start()
