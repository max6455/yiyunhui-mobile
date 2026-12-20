import subprocess,datetime,json,re,pathlib
s=subprocess.check_output(['curl','--max-time','25','-fsSL','--retry','2','https://www.boc.cn/sourcedb/whpj/']).decode()
assert re.search('货币名称\\s*</th>\\s*<th[^>]*>现汇买入价',s)
r=next(x for x in s.split('</tr>') if '>美元</td>' in x)
c=re.findall(r'<td[^>]*>\s*([^<]+?)\s*</td>',r)
v=float(c[1])/100
assert 1<v<20 and c[0]=='美元'
date=c[6] if ':' in c[6] else c[6]+' '+c[7]
assert re.search(r'\d\d:\d\d',date)
pathlib.Path('rate.json').write_text(json.dumps(dict(rate=v,date=date,checked=int(datetime.datetime.now().timestamp()))))
