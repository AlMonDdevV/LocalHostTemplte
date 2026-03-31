from flask import Flask, request, send_from_directory, redirect
import os

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

MAX_FILES = 10


def get_file_type(filename):
    ext = filename.rsplit('.', 1)[-1].lower()

    if ext in ['png', 'jpg', 'jpeg', 'gif', 'webp']:
        return 'Images'
    elif ext in ['mp4', 'mov', 'avi', 'mkv']:
        return 'Videos'
    elif ext in ['pdf', 'txt', 'doc', 'docx']:
        return 'Docs'
    else:
        return 'Other'


@app.route('/', methods=['GET', 'POST'])
def upload():
    files = os.listdir(UPLOAD_FOLDER)

    mobile = request.args.get('mobile', '0')

    if request.method == 'POST':
        if len(files) >= MAX_FILES:
            return "File limit reached (10 files max)"

        file = request.files.get('file')

        if file and file.filename != '':
            file.save(os.path.join(UPLOAD_FOLDER, file.filename))
            return redirect(f'/?mobile={mobile}')
        else:
            return redirect(f'/?mobile={mobile}')

    return render_page(files, 'All', mobile)


@app.route('/tab/<category>')
def tab(category):
    files = os.listdir(UPLOAD_FOLDER)
    mobile = request.args.get('mobile', '0')

    filtered = []
    for f in files:
        if category == 'All' or get_file_type(f) == category:
            filtered.append(f)

    return render_page(files, category, mobile, filtered)


@app.route('/delete/<filename>', methods=['POST'])
def delete_file(filename):
    path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(path):
        os.remove(path)

    mobile = request.args.get('mobile', '0')
    return redirect(f'/?mobile={mobile}')


@app.route('/files/<name>')
def files(name):
    return send_from_directory(UPLOAD_FOLDER, name)


def render_page(all_files, active_tab, mobile, filtered_files=None):
    if filtered_files is None:
        filtered_files = all_files

    is_mobile = (mobile == '1')

    file_items = ''.join([
        f'''
        <div class="card">
            <a href="/files/{f}" class="filename">{f}</a>
            <form action="/delete/{f}?mobile={mobile}" method="post">
                <button class="delete">Delete</button>
            </form>
        </div>
        '''
        for f in filtered_files
    ])

    tabs = ['All', 'Images', 'Videos', 'Docs', 'Other']
    tab_links = ''.join([
        f'<a class="tab active" href="/tab/{t}?mobile={mobile}">{t}</a>' if t == active_tab
        else f'<a class="tab" href="/tab/{t}?mobile={mobile}">{t}</a>'
        for t in tabs
    ])

    # 📱 Different layout if mobile mode
    mobile_css = '''
    .card { flex-direction: column; align-items: flex-start; }
    .delete { width: 100%; }
    input[type="submit"] { width: 100%; }
    input[type="file"] { width: 100%; }
    ''' if is_mobile else ''

    toggle = '0' if is_mobile else '1'
    toggle_text = 'Desktop Mode' if is_mobile else 'Phone Mode'

    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>File Server</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <link href="https://fonts.googleapis.com/css2?family=Hack&display=swap" rel="stylesheet">

        <style>
            body {{
                font-family: 'Hack', monospace;
                background-color: #0d0d0d;
                color: white;
                margin: 0;
                padding: 10px;
            }}

            .container {{
                max-width: 800px;
                margin: auto;
            }}

            h1 {{
                text-align: center;
            }}

            .tabs {{
                text-align: center;
                margin-bottom: 20px;
            }}

            .tab {{
                color: white;
                text-decoration: none;
                margin: 5px;
                padding: 8px 12px;
                border-radius: 8px;
                background-color: #1f1f1f;
            }}

            .tab.active {{
                background-color: #4CAF50;
            }}

            form.upload {{
                text-align: center;
                margin-bottom: 20px;
            }}

            .card {{
                background: #1a1a1a;
                padding: 10px;
                margin: 10px 0;
                border-radius: 10px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}

            .filename {{
                color: #4CAF50;
                text-decoration: none;
                word-break: break-all;
            }}

            .delete {{
                background-color: red;
                color: white;
                border: none;
                padding: 6px 10px;
                border-radius: 6px;
                cursor: pointer;
                font-family: 'Hack', monospace;
            }}

            {mobile_css}
        </style>
    </head>
    <body>

        <div class="container">

        <h1>File Server</h1>

        <div style="text-align:center; margin-bottom:10px;">
            <a href="/?mobile={toggle}">{toggle_text}</a>
        </div>

        <div class="tabs">
            {tab_links}
        </div>

        <form class="upload" method="post" enctype="multipart/form-data">
            <input type="file" name="file">
            <input type="submit" value="Upload">
        </form>

        <p style="text-align:center;"><b>{len(all_files)}/10 files used</b></p>

        <div>
            {file_items}
        </div>

        </div>

    </body>
    </html>
    '''


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
