"""
Flask Application for Caesar Cipher Web Application
Academic Cybersecurity Project
"""

import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_wtf.csrf import CSRFProtect, generate_csrf
from werkzeug.middleware.proxy_fix import ProxyFix
from cipher import encrypt, decrypt, bruteforce, get_alphabet_mapping, validate_input
import db

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
# Secret key for sessions and CSRF
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'caesar-cipher-academic-secret-key-2026')
app.config['WTF_CSRF_TIME_LIMIT'] = None  # No strict expiration during user session
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('RENDER', '').lower() == 'true'

csrf = CSRFProtect(app)

# Initialize database on startup
db.init_db()


@app.context_processor
def inject_csrf_token():
    """Make CSRF token available in templates and JavaScript."""
    return dict(csrf_token=generate_csrf)


@app.route('/')
def index():
    """Main dashboard page."""
    recent_history = db.get_history_records(limit=6)
    initial_alphabet = get_alphabet_mapping(3)
    return render_template('index.html',
                           recent_history=recent_history,
                           initial_alphabet=initial_alphabet,
                           active_page='home')


@app.route('/encrypt', methods=['POST'])
def handle_encrypt():
    """Handle encryption request via AJAX or Form submission."""
    is_json = request.is_json
    data = request.get_json(silent=True) if is_json else request.form

    message = data.get('message', '') if data else ''
    shift_raw = data.get('shift', 3) if data else 3

    try:
        shift = int(shift_raw)
    except (ValueError, TypeError):
        error_msg = "Shift key must be a valid integer between 1 and 25."
        if is_json:
            return jsonify({'success': False, 'error': error_msg}), 400
        flash(error_msg, 'danger')
        return redirect(url_for('index'))

    is_valid, error_msg = validate_input(message, shift)
    if not is_valid:
        if is_json:
            return jsonify({'success': False, 'error': error_msg}), 400
        flash(error_msg, 'danger')
        return redirect(url_for('index'))

    try:
        ciphertext = encrypt(message, shift)
        record_id = db.add_history_entry(message, ciphertext, 'encrypt', shift)
        alphabet_data = get_alphabet_mapping(shift)
        
        response_payload = {
            'success': True,
            'operation': 'encrypt',
            'original_message': message,
            'result_message': ciphertext,
            'shift': shift,
            'record_id': record_id,
            'alphabet': alphabet_data
        }
        
        if is_json:
            return jsonify(response_payload)
            
        flash("Message successfully encrypted!", "success")
        return render_template('index.html',
                               recent_history=db.get_history_records(limit=6),
                               initial_alphabet=alphabet_data,
                               result_data=response_payload,
                               active_page='home')
    except Exception as e:
        if is_json:
            return jsonify({'success': False, 'error': str(e)}), 500
        flash(f"Encryption failed: {str(e)}", 'danger')
        return redirect(url_for('index'))


@app.route('/decrypt', methods=['POST'])
def handle_decrypt():
    """Handle decryption request via AJAX or Form submission."""
    is_json = request.is_json
    data = request.get_json(silent=True) if is_json else request.form

    message = data.get('message', '') if data else ''
    shift_raw = data.get('shift', 3) if data else 3

    try:
        shift = int(shift_raw)
    except (ValueError, TypeError):
        error_msg = "Shift key must be a valid integer between 1 and 25."
        if is_json:
            return jsonify({'success': False, 'error': error_msg}), 400
        flash(error_msg, 'danger')
        return redirect(url_for('index'))

    is_valid, error_msg = validate_input(message, shift)
    if not is_valid:
        if is_json:
            return jsonify({'success': False, 'error': error_msg}), 400
        flash(error_msg, 'danger')
        return redirect(url_for('index'))

    try:
        plaintext = decrypt(message, shift)
        record_id = db.add_history_entry(message, plaintext, 'decrypt', shift)
        alphabet_data = get_alphabet_mapping(shift)
        
        response_payload = {
            'success': True,
            'operation': 'decrypt',
            'original_message': message,
            'result_message': plaintext,
            'shift': shift,
            'record_id': record_id,
            'alphabet': alphabet_data
        }
        
        if is_json:
            return jsonify(response_payload)
            
        flash("Message successfully decrypted!", "success")
        return render_template('index.html',
                               recent_history=db.get_history_records(limit=6),
                               initial_alphabet=alphabet_data,
                               result_data=response_payload,
                               active_page='home')
    except Exception as e:
        if is_json:
            return jsonify({'success': False, 'error': str(e)}), 500
        flash(f"Decryption failed: {str(e)}", 'danger')
        return redirect(url_for('index'))


@app.route('/bruteforce', methods=['POST'])
def handle_bruteforce():
    """Brute force all 25 shift keys for the given ciphertext."""
    is_json = request.is_json
    data = request.get_json(silent=True) if is_json else request.form

    ciphertext = data.get('ciphertext', '') if data else ''
    known_plaintext = data.get('known_plaintext', '') if data else ''

    if not ciphertext or not ciphertext.strip():
        msg = "Ciphertext cannot be empty."
        if is_json:
            return jsonify({'success': False, 'error': msg}), 400
        flash(msg, 'danger')
        return redirect(url_for('index'))

    try:
        results = bruteforce(ciphertext, known_plaintext if known_plaintext.strip() else None)
        return jsonify({
            'success': True,
            'ciphertext': ciphertext,
            'results': results,
            'total_keys': len(results)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/alphabet/<int:shift>')
def api_alphabet(shift):
    """Retrieve alphabet shift mapping for interactive frontend visualization."""
    if not (1 <= shift <= 25):
        shift = 3
    return jsonify(get_alphabet_mapping(shift))


@app.route('/history/delete/<int:item_id>', methods=['POST'])
def history_delete(item_id):
    """Delete single history record."""
    success = db.delete_history_entry(item_id)
    if request.is_json:
        return jsonify({'success': success, 'id': item_id})
    if success:
        flash("History record removed.", "info")
    else:
        flash("Record not found.", "warning")
    return redirect(url_for('index'))


@app.route('/history/clear', methods=['POST'])
def history_clear():
    """Clear all history records."""
    count = db.clear_all_history()
    if request.is_json:
        return jsonify({'success': True, 'cleared_count': count})
    flash(f"All history cleared ({count} records deleted).", "info")
    return redirect(url_for('index'))


@app.route('/health')
def health_check():
    """Health check endpoint for hosting providers like Render."""
    return jsonify({'status': 'ok'}), 200


@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html', content="<div class='container py-5 text-center text-white'><h2>404 - Page Not Found</h2><p class='text-muted'>The requested page does not exist.</p><a href='/' class='btn btn-primary mt-3'>Return Home</a></div>"), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template('base.html', content="<div class='container py-5 text-center text-white'><h2>500 - Server Error</h2><p class='text-muted'>An unexpected error occurred.</p><a href='/' class='btn btn-primary mt-3'>Return Home</a></div>"), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    host = '0.0.0.0' if 'PORT' in os.environ else '127.0.0.1'
    app.run(host=host, port=port, debug=debug)
