from flask import Flask, render_template, request, redirect, abort
from flask_sqlalchemy import SQLAlchemy
from hashids import Hashids
import validators

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    long_url = db.Column(db.String(500), nullable=False)
    visits = db.Column(db.Integer, default=0)

hashids = Hashids(min_length=6, salt="this is a secret salt")

@app.route('/', methods=['GET', 'POST'])
def index():
    error = None
    short_code = None
    if request.method == 'POST':
        long_url = request.form.get('long_url')
        if not validators.url(long_url):
            error = "Invalid URL"
        else:
            new_url = URLMap(long_url=long_url)
            db.session.add(new_url)
            db.session.commit()
            short_code = hashids.encode(new_url.id)
    return render_template("index.html", error=error, short_code=short_code)

@app.route('/<code>')
def redirect_to_url(code):
    ids = hashids.decode(code)
    if not ids:
        return abort(404)
    url = URLMap.query.get_or_404(ids[0])
    url.visits += 1
    db.session.commit()
    return redirect(url.long_url)

@app.route('/<code>/stats')
def stats(code):
    ids = hashids.decode(code)
    if not ids:
        return abort(404)
    url = URLMap.query.get_or_404(ids[0])
    return render_template("stats.html", code=code, long_url=url.long_url, visits=url.visits)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)