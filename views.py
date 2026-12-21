"""HTML for every page of the shop."""
from __future__ import annotations

from html import escape

from catalog import PRODUCTS, STORE, art, yen
from pricing import CANCEL_FEE_MIN, CANCEL_FEE_PERCENT, VAT_PERCENT, order_totals

T = dict(
    login='ログイン', alert='ログイン通知', email='メールアドレス', password='パスワード',
    bad_login='ログイン情報が正しくありません', home='ホーム', hello='こんにちは、{who}さん',
    cart='カート', item_count='商品数', order_btn='注文する', new_order='新規注文', total='合計金額',    order1='注文 1', state='注文状況', state_text='配達済み — キャンセル不可', fee='キャンセル料',
    not_found='ページなし', not_found_text='このページはありません')

CSS = ('body{margin:0;font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;background:#f4f6f8;color:#1f2933}'
       'header{background:#14213d;color:#fff;display:flex;justify-content:space-between;align-items:center;padding:12px 24px}'
       '.brand{font-weight:700;font-size:20px}header a{color:#fff;text-decoration:none;background:rgba(255,255,255,.18);'
       'padding:8px 16px;border-radius:20px;font-weight:600}'
       'main{max-width:960px;margin:24px auto;padding:0 16px}h1{font-size:26px;margin:0 0 12px}h2{font-size:18px}'
       '.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:16px}'
       '.card{background:#fff;border-radius:12px;box-shadow:0 1px 4px rgba(0,0,0,.12);display:block;padding:12px;'
       'text-decoration:none;color:inherit}.card svg,.hero svg{display:block;width:100%;height:auto;background:#eef1f6;'
       'border-radius:8px}.card .n{display:block;font-weight:600;margin-top:8px}.card .p{display:block;color:#c1121f;'
       'font-weight:700}.panel{background:#fff;border-radius:12px;box-shadow:0 1px 4px rgba(0,0,0,.12);padding:20px;'
       'max-width:520px}.hero{max-width:360px;margin-bottom:12px}label{display:block;margin:10px 0}'
       'input{font-size:16px;padding:8px;border:1px solid #c5ccd6;border-radius:6px;width:100%;box-sizing:border-box}'
       '.btn{display:inline-block;background:#e63946;color:#fff;border:0;border-radius:8px;padding:12px 28px;'
       'font-size:16px;font-weight:700;text-decoration:none;cursor:pointer;margin-top:12px}'
       'ul.lines{list-style:none;padding:0}ul.lines li{padding:10px 0;border-bottom:1px solid #e4e7eb}'
       '.sum{display:grid;grid-template-columns:1fr auto;gap:6px 24px;margin-top:12px}.sum p{margin:0;text-align:right}'
       '.sum .t{font-weight:700;font-size:18px}[role=alert]{color:#c1121f;min-height:1.2em}')

Lines = list[tuple[int, str, int, int]]      # (product id, name, unit price, quantity)


def page(title: str, body: str, cart: int | None = None) -> bytes:
    """Wrap `body` in the store frame; `cart` is the item count shown in the header link (None: no link)."""
    link = f'<a href="/cart">カートを見る（{cart}）</a>' if cart is not None else ''
    return (f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>{escape(title)}</title>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body>'
            f'<header><span class="brand">{STORE}</span>{link}</header><main>{body}</main></body></html>').encode()


def login(msg: str = '') -> bytes:
    return page(T['login'], f'<div class="panel"><h1>{T["login"]}</h1>'
                            f'<p role="alert" aria-label="{T["alert"]}">{msg}</p>'
                            '<form method="post" action="/login">'
                            f'<label>{T["email"]} <input name="email" type="text"></label>'
                            f'<label>{T["password"]} <input name="password" type="password"></label>'
                            f'<button class=btn type="submit">{T["login"]}</button></form></div>')


def not_found(count: int | None = None) -> bytes:
    return page(T['not_found'], f'<p>{T["not_found_text"]}</p>', count)


def home(who: str, count: int) -> bytes:
    cards = ''.join(f'<a class="card" href="/products/{pid}" aria-label="{n} {yen(pr)}">{art(pid)}'
                    f'<span class="n">{n}</span><span class="p">{yen(pr)}</span></a>'
                    for pid, (n, pr) in PRODUCTS.items())
    return page(T['home'], f'<h1>{T["home"]}</h1><p>{T["hello"].replace("{who}", escape(who))}</p>'
                           f'<h2>商品一覧</h2><div class="grid">{cards}</div>', count)


def product(pid: int, count: int) -> bytes:
    n, pr = PRODUCTS[pid]
    return page(n, f'<h1>{n}</h1><div class="hero">{art(pid)}</div>'
                   f'<p>価格（税抜）：{yen(pr)}</p>'
                   f'<form method="post" action="/cart/add"><input type="hidden" name="product" value="{pid}">'
                   '<label>数量 <input name="qty" type="number" value="1" min="1" max="9"></label>'
                   '<button class="btn" type="submit">カートに入れる</button></form>'
                   '<p><a href="/home">商品一覧に戻る</a></p>', count)


def cart(lines: Lines, count: int) -> bytes:
    if not lines:
        return page(T['cart'], f'<h1>{T["cart"]}</h1><p>カートは空です</p>', count)
    rows = ''.join(f'<li>{n} ／ 単価 {yen(pr)} ／ 数量 {q} ／ 金額 {yen(pr * q)}</li>' for _, n, pr, q in lines)
    subtotal = order_totals([(pr, q) for _, _, pr, q in lines])[0]
    return page(T['cart'], f'<h1>{T["cart"]}</h1><ul class="lines">{rows}</ul>'
                           f'<p>小計（税抜）：{yen(subtotal)}</p>'
                           f'<a class="btn" role="button" href="/order/new">{T["order_btn"]}</a>', count)


def new_order(lines: Lines, count: int) -> bytes:
    rows = ''.join(f'<li>{n} × {q}</li>' for _, n, _, q in lines)
    subtotal, vat, total = order_totals([(pr, q) for _, _, pr, q in lines])
    return page(T['new_order'], f'<h1>{T["new_order"]}</h1><ul class="lines">{rows}</ul><div class="sum">'
                                f'<span>{T["item_count"]}</span><p role="status" aria-label="{T["item_count"]}">{count}</p>'
                                f'<span>小計</span><p role="status" aria-label="小計">{yen(subtotal)}</p>'
                                f'<span>VAT</span><p role="status" aria-label="VAT">{yen(vat)}（{VAT_PERCENT}%）</p>'
                                f'<span class="t">{T["total"]}</span><p class="t" role="status" aria-label="{T["total"]}">'
                                f'{yen(total)}（VAT {VAT_PERCENT}%込み）</p></div>', count)


def order_one(count: int) -> bytes:
    fee = f'キャンセル料：注文金額の{CANCEL_FEE_PERCENT}%、最低{CANCEL_FEE_MIN:,} VND'
    return page(T['order1'], f'<h1>{T["order1"]}</h1>'
                             f'<p role="status" aria-label="{T["state"]}">{T["state_text"]}</p>'
                             f'<p role="status" aria-label="{T["fee"]}">{fee}</p>', count)
