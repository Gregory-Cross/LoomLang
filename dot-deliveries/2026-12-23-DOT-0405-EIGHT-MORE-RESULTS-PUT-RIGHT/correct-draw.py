from pathlib import Path
p=Path('draw.py');s=p.read_text()
# Exact scope: never use words "record consistency" or objective provenance verification.
s=s.replace('It checks the order of the lines, the balances and what each stop lacked. It does not notice a step\nleft out just before the end. It does not check the prices, the names of values, the branches or the\nresult: for those, run the evaluator again.','Checks selected line-order and balance relations, not completeness or correctness of a run. A missing final step, altered result, price, names, branches and some contradictory references can pass. The supplied provenance label is not verified.')
# rule due strict state: expected one adjacent unpaid selection or matched/unmatched for paid.
s=s.replace("due==(x['site'],x['visit'],prefix)),'missing rule selection'); called=due; due=None","due[:3]==(x['site'],x['visit'],prefix)),'missing rule selection'); called=due; due=None")
s=s.replace("else: price=optional_pair(x['requested']); optional_pair(x['deficits'])","else:\n                price=optional_pair(x['requested']); optional_pair(x['deficits']);require(price[0] is not None and x['deficits'][0] is not None,'missing exact work quote or deficit')")
s=s.replace("if x['source']['target'] in ruled and 'stop' not in term: due=(x['site'],x['visit'],prefix)","if x['source']['target'] in ruled and 'stop' not in term: due=(x['site'],x['visit'],prefix,'paid')")
s=s.replace("if x['event'] in ('add','sub','compare') and 'operands' in x['source']:","if x['event'] in ('add','sub','compare','get','length') and 'operands' in x['source']:")
s=s.replace("texts.append(f'REFUSED: {stop[\"axis\"]} is short by {short[0] or short[1]}'+(f', construction by {short[1]}' if short[0] and short[1] else ''))","""if short[0]:marks.append('short-work')
                    if short[1]:marks.append('short-construction')
                    texts.append(f'REFUSED: {stop["axis"]} is short by {short[0] or short[1]}'+(f', construction by {short[1]}' if short[0] and short[1] else '')+('; construction shortage unknown' if short[1] is None else ''))""")
s=s.replace("balance=after\n            label=f'{x[\"event\"]} {x[\"site\"]}'","""if x['event']=='call':
                target=x.get('source',{}).get('target')
                if target is not None:texts.append('calls definition '+dump(target))
                if not paid and target in ruled:due=(x['site'],x['visit'],prefix,'unpaid')
            balance=after
            label=f'{x["event"]} {dump(x["site"])}'""")
s=s.replace("'rule-selection':'rules of '+str(x.get('target'))","'rule-selection':'rules of '+dump(x.get('target'))")
s=s.replace("}.get(x['transition'],'?')+', '+x['site']","}.get(x['transition'],'?')+', '+dump(x['site'])+(f', visit {x[\"visit\"]}' if 'visit'in x else '')")
s=s.replace("texts.append('on '+(f'{h[\"choice\"]}.{h[\"alternative\"]}' if h['kind']=='case' else 'a '+str(h['kind']))+': '+('goes to '+body['site'] if body else 'no branch, returns none'))","texts.append('on '+(f'{dump(h[\"choice\"])}.{h[\"alternative\"]}' if h['kind']=='case' else 'a '+str(h['kind']))+': '+(('else: ' if x['selection'].get('kind')=='else' else '')+'goes to '+dump(body['site']) if body else 'no branch, returns none'))")
s=s.replace("require(called or x['selection']=='unreached','rule selection without its call')","require(called is not None and (x['selection']=='unreached')==(called[3]=='unpaid'),'rule selection without its unique call')")
# let-binding fields are copied if present (not separately derived).
s=s.replace("if x['transition']=='analysis-select':\n                h=", """if x['transition']=='let-extension':
                for name in ('binding','binder','reference','value','initializer_reference','bound_at_prefix'):
                    if name in x:texts.append(name+': '+dump(x[name]))
            if x['transition']=='analysis-select':
                h=""")
# provenance label; future synthetic only (also enforce for direct draw).
s=s.replace("t(f'Run {name}',20,bold=True)","require(names_mode!='fresh-candidate' or provenance=='synthetic','fresh-name candidate requires synthetic label')\n    t('Run '+dump(name)+'; batch '+dump(batch),20,bold=True)")
s=s.replace("t(f'{provenance}; '+","t(f'Caller-supplied label (not verified): {provenance}; '+")
s=s.replace("        t('Pairs: work, construction. Work is the reference tariff, not time. Construction counts logical cells built, even when a name is reused; not live memory. Paid means consumed; left means remaining.',15,cap=10)\n        t('A name identifies a recorded reference, not necessarily its numerical value. Invocation = activation. Dash = unknown component.',15,cap=7)","        t('Pairs: work, construction. Paid = consumed; left = remaining. Dash = unknown.',15,cap=5)")
a=s.index('        N=len(rows); limit=40;');b=s.index("        if mode!='ledger':",a)
s=s[:a]+'''        N=len(rows);limit=40
        terminal=[i for i,r in enumerate(rows) if 'stop'in r[3]or any(z.startswith('UNMATCHED')for z in r[4])]
        require(len(terminal)<=1,'multiple terminal events')
        bsize=max(1,(N+37)//38)if N>limit else 1
        def groups(v):return [v[i:i+bsize]for i in range(0,len(v),bsize)]
        if terminal:
            k=terminal[0];bins=groups(rows[:k])+[rows[k:k+1]]+groups(rows[k+1:])
        else:bins=groups(rows)
        require(len(bins)<=limit,'group display cap')
'''+s[b:]
s=s.replace("if any(z.startswith('REFUSED: ') and ('work is short','construction')[i] in z for z in r[4]):","if ('short-work','short-construction')[i] in r[3]:")
s=s.replace("t('× marks refused request, no debit for that request. Charts show approximate visual scale; list has exact numbers.',15,cap=6)","t('× = known positive shortage, no debit for that request. Chart approximate; numbers exact.',15,cap=6)")
s=s.replace("A dot is the balance after a group of lines; the steps between are not drawn.","A dot is the balance after a group; hidden individual steps except the terminal stop/failure, always shown.")
s=s.replace("t(f'{N} private lines, {len(bins)} displayed groups; {N-len(bins)} individual line rows omitted. No within-group order, individual price, name or step shape shown; sums and end balances exact.',15,cap=10)","t(f'{N} private lines, {len(bins)} displayed groups; {N-len(bins)} individual line rows omitted. Stop or failure shown separately; group sums and end balances exact.',15,cap=8)")
s=s.replace("else: t((f'NOT PAID; requested {amounts(price)}; ' if price else '')+f'left {amounts(b)}',15,36)","else: t((f'NOT PAID; requested {amounts(price)}; ' if price is not None else 'NOT PAID; before quote, no price; ')+f'left {amounts(b)}',15,36)")
s=s.replace("z not in ('call','stop')","z not in ('call','stop','short-work','short-construction')")
s=s.replace("            c=collections.Counter(m for r in rows for m in r[3]); y+=6","""            for k in terminal:
                n,b,label,marks,texts,price,paid=rows[k]
                t(f'{n}. {label}',bold=True,color=ALARM)
                t(('no price; ' if price is False else 'paid '+amounts(price)+'; ' if paid else 'NOT PAID; requested '+amounts(price)+'; ' if price is not None else 'NOT PAID; before quote, no price; ')+'left '+amounts(b),15,36)
                for z in texts:t(z,15,36)
            c=collections.Counter(m for r in rows for m in r[3]); y+=6""")
s=s.replace("Checked: the order of the lines and the sums. Copied from the record and not checked: prices, names, branches and the result. A step left out just before the end is not noticed.","Checked selected line order and balance sums, not the run or completeness. Prices, names, branches and result copied, not verified. A missing final step or contradictory reference can pass. Work is not time; construction is not live memory.")
p.write_text(s)
