import os

from flask import Flask, render_template_string, request

import bincom_test as b

app = Flask(__name__)

PAGE = """
<!doctype html>
<title>Bincom Python Test</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  body{font-family:sans-serif;max-width:640px;margin:1.5rem auto;padding:0 1rem;line-height:1.5}
  h1{font-size:1.4rem} h2{font-size:1.05rem;margin-top:1.5rem}
  table{border-collapse:collapse;width:100%} td,th{border:1px solid #ccc;padding:4px 8px;text-align:left}
  input{padding:6px} button{padding:6px 12px}
</style>
<h1>Bincom Python Test</h1>
<p>Data source: {{ src }}</p>

<h2>Colour frequencies</h2>
<table>
  <tr><th>Colour</th><th>Frequency</th></tr>
  {% for c, n in rows %}<tr><td>{{ c }}</td><td>{{ n }}</td></tr>{% endfor %}
</table>

<h2>Answers</h2>
<table>
  <tr><td>1. Mean colour</td><td>{{ mean }}</td></tr>
  <tr><td>2. Most worn</td><td>{{ worn }}</td></tr>
  <tr><td>3. Median colour</td><td>{{ median }}</td></tr>
  <tr><td>4. Variance</td><td>{{ variance }}</td></tr>
  <tr><td>5. P(red)</td><td>{{ prob }}</td></tr>
  <tr><td>8. Random binary &rarr; base 10</td><td>{{ bits }} &rarr; {{ dec }}</td></tr>
  <tr><td>9. Sum of first 50 Fibonacci</td><td>{{ fib }}</td></tr>
</table>

<h2>7. Recursive search</h2>
<p>List: {{ nums }}</p>
<form method="get">
  <input name="n" type="number" placeholder="Number" value="{{ q }}" required>
  <button>Search</button>
</form>
{% if result is not none %}<p>{{ result }}</p>{% endif %}
"""


def load_freq():
    url = os.environ.get("DATABASE_URL")
    if url and b.psycopg2:
        try:
            with b.psycopg2.connect(url) as conn, conn.cursor() as cur:
                cur.execute(
                    "SELECT colour, frequency FROM colour_frequency "
                    "ORDER BY frequency DESC, colour"
                )
                rows = cur.fetchall()
            if rows:
                return rows, "PostgreSQL (colour_frequency table)"
        except Exception:
            pass
    return b.freq.most_common(), "computed from page data (database not reachable)"


@app.route("/")
def index():
    rows, source = load_freq()
    nums = [4, 8, 15, 16, 23, 42]
    q = request.args.get("n", "")
    result = None
    if q.lstrip("-").isdigit():
        i = b.search(nums, int(q))
        result = f"{q} found at index {i}" if i != -1 else f"{q} not found"
    bits, dec = b.random_binary()
    return render_template_string(
        PAGE,
        rows=rows,
        src=source,
        mean=", ".join(b.mean_colour()),
        worn=", ".join(b.most_worn()),
        median=", ".join(b.median_colour()),
        variance=round(b.variance(), 2),
        prob=f"{b.prob_red():.4f} ({b.freq['RED']}/{len(b.colours)})",
        bits=bits,
        dec=dec,
        fib=b.fib_sum(),
        nums=nums,
        q=q,
        result=result,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
