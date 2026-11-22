#!/usr/bin/env python3
"""Inspect Marutsu: session state from his Chrome cookies + cart form shape."""
import re, sys
import browser_cookie3
from curl_cffi import requests

cj = browser_cookie3.chrome(domain_name='marutsu.co.jp')
names = [c.name for c in cj]
print('cookies:', names)

s = requests.Session(impersonate='firefox144', cookies=cj)
top = s.get('https://www.marutsu.co.jp/', timeout=30)
print('top status', top.status_code, 'len', len(top.text))
for mark in ['ログアウト', 'ログイン', 'マイページ', '様', 'カート']:
    print(mark, mark in top.text)

url = 'https://www.marutsu.co.jp/pc/i/56437/'
p = s.get(url, timeout=30)
print('product status', p.status_code, 'len', len(p.text))
open('/tmp/marutsu_prod.html', 'w').write(p.text)
for m in re.finditer(r'<form[^>]*>', p.text):
    print('FORM:', m.group(0)[:300])
for m in re.finditer(r'(cart|Cart|CART)[^"\' ]*', p.text):
    print('cartref:', m.group(0)[:120])
    break
