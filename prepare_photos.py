"""Optional build-time download of licensed, known Commons originals."""
from pathlib import Path
import io,time
import requests
from PIL import Image,ImageOps
from visual_cases import PHOTOS,image_url

out=Path('photos')
out.mkdir(exist_ok=True)
headers={'User-Agent':'UrbanCityExplorer/2.0 (https://github.com/StevenAmet/urban-intelligence-ai-platform)'}
failures=[]
for key,p in PHOTOS.items():
    path=out/(key+'.jpg')
    if path.exists():continue
    for attempt in range(2):
        try:
            with requests.get(image_url(p),headers=headers,stream=True,timeout=(10,60)) as response:
                response.raise_for_status()
                if not response.headers.get('Content-Type','').startswith('image/'):raise ValueError('Not an image')
                data=bytearray()
                for chunk in response.iter_content(65536):
                    data.extend(chunk)
                    if len(data)>32_000_000:raise ValueError('Image download exceeds 32 MB')
            with Image.open(io.BytesIO(data)) as original:
                im=ImageOps.exif_transpose(original).convert('RGB')
                im.thumbnail((1400,1400))
                im.save(path,format='JPEG',quality=86,optimize=True)
            print(f'{key}: saved {path.stat().st_size} bytes')
            break
        except Exception as e:
            print(f'{key}: attempt {attempt+1} failed: {e}')
            if attempt==1:failures.append(key)
            else:time.sleep(3)
    time.sleep(1)
print('Missing photos:',failures)
if failures:print('The app uses linked Commons originals for any missing files.')
