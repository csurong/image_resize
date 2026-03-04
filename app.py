import os
from flask import Flask, request, render_template, send_file, jsonify
from PIL import Image
import io
import math

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 最大上传50MB
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# 确保目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)


def resize_image_to_target_size(image, target_size_kb, format='JPEG'):
    """
    调整图片大小到目标文件大小
    通过二分查找找到合适的质量参数
    确保输出大小不超过目标大小
    """
    target_size_bytes = target_size_kb * 1024

    # 如果是PNG，先转换为RGB模式
    if image.mode in ('RGBA', 'P'):
        # 保存透明背景为白色
        background = Image.new('RGB', image.size, (255, 255, 255))
        if image.mode == 'P':
            image = image.convert('RGBA')
        background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
        image = background
    elif image.mode != 'RGB':
        image = image.convert('RGB')

    # 先检查原始图片是否已经小于目标大小
    buffer = io.BytesIO()
    image.save(buffer, format=format, quality=95)
    original_size = buffer.tell()

    if original_size <= target_size_bytes:
        return buffer.getvalue()

    # 二分查找最佳质量 - 找到不超过目标大小的最大质量
    min_quality = 1
    max_quality = 95
    best_buffer = None

    while min_quality <= max_quality:
        mid_quality = (min_quality + max_quality) // 2

        buffer = io.BytesIO()
        image.save(buffer, format=format, quality=mid_quality)
        current_size = buffer.tell()

        if current_size <= target_size_bytes:
            # 这个质量满足要求，记录下来并尝试更高质量
            best_buffer = buffer
            min_quality = mid_quality + 1
        else:
            # 太大了，需要降低质量
            max_quality = mid_quality - 1

    # 如果找到了合适的质量
    if best_buffer is not None and best_buffer.tell() <= target_size_bytes:
        return best_buffer.getvalue()

    # 如果质量调整无法达到目标，尝试缩小尺寸
    scale = 0.9
    while scale > 0.1:
        new_width = int(image.width * scale)
        new_height = int(image.height * scale)
        resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # 对缩放后的图片再次进行二分查找
        min_quality = 1
        max_quality = 95
        best_buffer = None

        while min_quality <= max_quality:
            mid_quality = (min_quality + max_quality) // 2

            buffer = io.BytesIO()
            resized_image.save(buffer, format=format, quality=mid_quality)
            current_size = buffer.tell()

            if current_size <= target_size_bytes:
                best_buffer = buffer
                min_quality = mid_quality + 1
            else:
                max_quality = mid_quality - 1

        if best_buffer is not None and best_buffer.tell() <= target_size_bytes:
            return best_buffer.getvalue()

        scale -= 0.1

    # 最后尝试最低质量 + 最小尺寸
    buffer = io.BytesIO()
    min_image = image.resize((int(image.width * 0.1), int(image.height * 0.1)), Image.Resampling.LANCZOS)
    min_image.save(buffer, format=format, quality=1)
    return buffer.getvalue()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({'error': '没有选择文件'}), 400

    file = request.files['file']
    target_size = request.form.get('target_size', type=int)

    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400

    if not target_size or target_size <= 0:
        return jsonify({'error': '请输入有效的目标大小'}), 400

    try:
        # 读取图片
        image = Image.open(file.stream)
        original_format = image.format or 'JPEG'

        # 获取原始大小
        file.stream.seek(0)
        original_size = len(file.stream.read())
        file.stream.seek(0)

        # 处理图片
        output_format = 'JPEG' if original_format.upper() in ['JPEG', 'JPG', 'PNG', 'WEBP'] else original_format
        processed_data = resize_image_to_target_size(image, target_size, output_format)
        new_size = len(processed_data)

        # 保存处理后的图片
        output_filename = f"resized_{file.filename.rsplit('.', 1)[0]}.jpg"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

        with open(output_path, 'wb') as f:
            f.write(processed_data)

        return jsonify({
            'success': True,
            'original_size': original_size,
            'new_size': new_size,
            'target_size': target_size * 1024,
            'download_url': f'/download/{output_filename}'
        })

    except Exception as e:
        return jsonify({'error': f'处理失败: {str(e)}'}), 500


@app.route('/download/<filename>')
def download(filename):
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({'error': '文件不存在'}), 404


if __name__ == '__main__':
    app.run(debug=True, port=5000)