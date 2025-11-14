import cv2
import numpy as np
from sklearn.cluster import KMeans
from PIL import Image
import svgwrite
from dmc_colors import get_dmc_colors_list


class ImageProcessor:
    def __init__(self):
        self.dmc_colors, self.dmc_codes = get_dmc_colors_list()

    def load_image(self, image_path, max_size=None):
        """Загрузка и подготовка изображения"""
        image = cv2.imread(image_path)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        if max_size:
            h, w = image.shape[:2]
            if h > w:
                new_h = max_size
                new_w = int(w * max_size / h)
            else:
                new_w = max_size
                new_h = int(h * max_size / w)
            image = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)

        return image

    def reduce_colors_kmeans(self, image, max_colors):
        """Уменьшение количества цветов с помощью K-means кластеризации"""
        pixels = image.reshape(-1, 3)
        kmeans = KMeans(n_clusters=min(max_colors, len(self.dmc_colors)), random_state=42)
        labels = kmeans.fit_predict(pixels)
        reduced_colors = kmeans.cluster_centers_.astype(int)
        reduced_image = reduced_colors[labels].reshape(image.shape)
        return reduced_image, reduced_colors, labels.reshape(image.shape[:2])

    def map_to_dmc(self, colors):
        """Сопоставление цветов с палитрой DMC"""
        dmc_mapped = []
        color_mapping = {}

        for color in colors:
            # Находим ближайший DMC цвет
            distances = []
            for dmc_color in self.dmc_colors:
                distance = np.sqrt(np.sum((color - dmc_color) ** 2))
                distances.append(distance)

            closest_idx = np.argmin(distances)
            dmc_color = self.dmc_colors[closest_idx]
            dmc_code = self.dmc_codes[closest_idx]

            if dmc_code not in color_mapping:
                color_mapping[dmc_code] = {
                    'color': dmc_color,
                    'symbol': self._get_symbol(len(color_mapping)),
                    'count': 0
                }

            dmc_mapped.append(dmc_color)
            color_mapping[dmc_code]['count'] += 1

        return np.array(dmc_mapped), color_mapping

    def _get_symbol(self, index):
        """Генерация символов для легенды"""
        symbols = ['■', '▲', '●', '★', '♦', '♥', '♣', '♠', '☀', '☁', '☂', '☃']
        if index < len(symbols):
            return symbols[index]
        else:
            return chr(65 + index - len(symbols))  # A, B, C, ...

    def process_image(self, image_path, max_colors, max_size):
        """Основной метод обработки изображения"""
        # Загрузка и изменение размера
        image = self.load_image(image_path, max_size)

        # Уменьшение количества цветов
        reduced_image, colors, labels = self.reduce_colors_kmeans(image, max_colors)

        # Сопоставление с DMC палитрой
        dmc_colors, color_mapping = self.map_to_dmc(colors)

        # Создание схемы с DMC цветами
        dmc_scheme = dmc_colors[labels]

        return dmc_scheme, color_mapping, labels.shape