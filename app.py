import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# In-memory data store (slop tier)
posts = {}
users = {}
circles = []

# Seed some fake data
def seed_data():
    # Users
    usernames = ['pretendreader42', 'bookhoarder99', 'sparknotes_sam', 'coverjudge_emma']
    for u in usernames:
        users[u] = {'username': u, 'bio': 'Professional pretender', 'joined': datetime.now(), 'friends': [], 'circles': []}
    # Circles
    circles.append({'name': 'The Never-Read Book Club', 'description': 'We meet never.', 'members': ['pretendreader42', 'bookhoarder99']})
    circles.append({'name': 'SparkNotes Appreciation Society', 'description': 'Reading summaries since college.', 'members': ['sparknotes_sam']})
    circles.append({'name': 'Back-Cover Critics', 'description': 'We judge books by their covers (and blurbs).', 'members': ['coverjudge_emma']})
    # Posts
    posts[1] = {
        'id': 1,
        'title': 'Infinite Jest',
        'author': 'David Foster Wallace',
        'progress': 12,
        'rating': 4,
        'review': 'A sprawling masterpiece... or so I hear. I read the first footnote and felt accomplished.',
        'motivational_lie': 'Only 1,000 pages to go! You got this!',
        'user': 'pretendreader42',
        'timestamp': datetime.now(),
        'likes': [],
        'comments': []
    }
    posts[2] = {
        'id': 2,
        'title': 'Ulysses',
        'author': 'James Joyce',
        'progress': 3,
        'rating': 5,
        'review': 'The stream of consciousness is so deep. I got to page 10 and fell asleep. Five stars.',
        'motivational_lie': 'You\'re basically a genius for attempting this.',
        'user': 'bookhoarder99',
        'timestamp': datetime.now(),
        'likes': [],
        'comments': []
    }
    posts[3] = {
        'id': 3,
        'title': 'The Catcher in the Rye',
        'author': 'J.D. Salinger',
        'progress': 50,
        'rating': 3,
        'review': 'I read the SparkNotes and it\'s about a whiny teenager. Relatable.',
        'motivational_lie': 'Halfway there! Well, you will be if you ever open it again.',
        'user': 'sparknotes_sam',
        'timestamp': datetime.now(),
        'likes': [],
        'comments': []
    }
    posts[4] = {
        'id': 4,
        'title': 'War and Peace',
        'author': 'Leo Tolstoy',
        'progress': 1,
        'rating': 2,
        'review': 'The back cover says it\'s about Russian aristocracy. Sounds boring. 2 stars.',
        'motivational_lie': 'Every masterpiece starts with page one. (You\'re still on page one after three months.)',
        'user': 'coverjudge_emma',
        'timestamp': datetime.now(),
        'likes': [],
        'comments': []
    }

seed_data()

@app.route('/')
def index():
    # If user not set, prompt
    username = session.get('username')
    if not username:
        return render_template('index.html', username=None, posts=posts, circles=circles)
    # Show all posts sorted by time descending
    sorted_posts = sorted(posts.values(), key=lambda p: p['timestamp'], reverse=True)
    return render_template('index.html', username=username, posts=sorted_posts, circles=circles)

@app.route('/set_username', methods=['POST'])
def set_username():
    username = request.form.get('username', '').strip()
    if username:
        session['username'] = username
        if username not in users:
            users[username] = {'username': username, 'bio': 'New pretender', 'joined': datetime.now(), 'friends': [], 'circles': []}
    return redirect(url_for('index'))

@app.route('/post', methods=['POST'])
def create_post():
    username = session.get('username')
    if not username:
        return redirect(url_for('index'))
    title = request.form.get('title', '').strip()
    author = request.form.get('author', '').strip()
    progress = int(request.form.get('progress', 0))
    rating = int(request.form.get('rating', 1))
    review = request.form.get('review', '').strip()
    motivational_lie = request.form.get('motivational_lie', 'You\'re doing great! (Probably.)').strip()
    if not title or not author:
        return redirect(url_for('index'))
    new_id = max(posts.keys()) + 1 if posts else 1
    posts[new_id] = {
        'id': new_id,
        'title': title,
        'author': author,
        'progress': progress,
        'rating': rating,
        'review': review,
        'motivational_lie': motivational_lie,
        'user': username,
        'timestamp': datetime.now(),
        'likes': [],
        'comments': []
    }
    return redirect(url_for('index'))

@app.route('/like/<int:post_id>', methods=['POST'])
def like_post(post_id):
    username = session.get('username')
    if not username:
        return redirect(url_for('index'))
    post = posts.get(post_id)
    if post:
        if username in post['likes']:
            post['likes'].remove(username)
        else:
            post['likes'].append(username)
    return redirect(url_for('index'))

@app.route('/comment/<int:post_id>', methods=['POST'])
def add_comment(post_id):
    username = session.get('username')
    if not username:
        return redirect(url_for('index'))
    text = request.form.get('text', '').strip()
    if text:
        post = posts.get(post_id)
        if post:
            post['comments'].append({'user': username, 'text': text, 'timestamp': datetime.now()})
    return redirect(url_for('index'))

@app.route('/profile/<username>')
def profile(username):
    user = users.get(username)
    if not user:
        return redirect(url_for('index'))
    user_posts = [p for p in posts.values() if p['user'] == username]
    # Sort by time descending
    user_posts.sort(key=lambda p: p['timestamp'], reverse=True)
    # Get circles user is in
    user_circles = [c for c in circles if username in c['members']]
    return render_template('profile.html', user=user, posts=user_posts, circles=user_circles)

@app.route('/join_circle/<circle_name>', methods=['POST'])
def join_circle(circle_name):
    username = session.get('username')
    if not username:
        return redirect(url_for('index'))
    for circle in circles:
        if circle['name'] == circle_name:
            if username not in circle['members']:
                circle['members'].append(username)
            break
    return redirect(request.referrer or url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
# not sure why
# hmm
