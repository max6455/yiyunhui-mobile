import datetime as dt, json, pathlib, re, subprocess, time
zone=dt.timezone(dt.timedelta(hours=8))
P=pathlib.Path
def parse(s):
    def cells(row,tag):
        return [re.sub('<[^>]+>','',v).strip() for v in re.findall(fr'<{tag}\b[^>]*>(.*?)</{tag}>',row,re.S|re.I)]
    for row in re.split('</tr>',s,flags=re.I):
        h=cells(row,'th')
        if '现汇买入价' in h: header=h
        c=cells(row,'td')
        if not c or c[0]!='美元': continue
        data=dict(zip(header,c))
        v=round(float(data['现汇买入价'])/100,6)
        date=data['发布日期'].replace('-','/')
        if ':' not in date:date+=' '+data['发布时间']
        issued=dt.datetime.strptime(date,'%Y/%m/%d %H:%M:%S').replace(tzinfo=zone)
        now=int(time.time())
        if not 1<v<20 or issued.timestamp()>now+300: raise ValueError('Invalid quote')
        return dict(rate=v,date=date,checked=now,issued=int(issued.timestamp()))
    raise ValueError('No USD row')

if __name__=='__main__':
    archive=P('daily.json')
    history=json.loads(archive.read_text()) if archive.exists() else {}
    for i,domain in enumerate(['www.boc.cn','www.bankofchina.com']*2):
        try:
            s=subprocess.check_output(['curl','--max-time','18','-fsSL',f'https://{domain}/sourcedb/whpj/']).decode()
            q=parse(s)
            if history and q['issued']<history[max(history)]['issued']:raise ValueError('Older than daily archive')
            break
        except Exception as error:
            print(domain,error)
            if i==3:raise
            time.sleep(2**(i+1))
    P('rate.json').write_text(json.dumps(q))
    key=dt.datetime.now(zone).date().isoformat()
    if key not in history:
        history[key]=q
        archive.write_text(json.dumps(history,indent=2,sort_keys=True)+'\n')
