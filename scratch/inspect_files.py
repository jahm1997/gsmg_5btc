with open('gsmg_puzzle.html', 'rb') as f:
    data = f.read()
print('Header:', data[:8])
print('Is PNG:', data.startswith(b'\x89PNG\r\n\x1a\n'))
if data.startswith(b'\x89PNG\r\n\x1a\n'):
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(data))
    print('Image size:', im.size)
    print('Image mode:', im.mode)
