import os

index_html = '''<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Philmont Scout Ranch Documentary</title>
  <style>
    body {
      margin: 0;
      background-color: #111111;
      font-family: 'Inter', sans-serif;
    }
  </style>
</head>
<body>
  <div id="root"></div>
</body>
</html>
'''

with open("videos/philmont/project/index.html", "w") as f:
    f.write(index_html)

print("Created index.html")
