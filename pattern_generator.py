import svgwrite
from PIL import Image, ImageDraw, ImageFont
import numpy as np


class PatternGenerator:
    def __init__(self):
        self.cell_size = 20  # размер ячейки для крестика
        self.grid_spacing = 10  # интервал для счетных линий

    def create_svg_pattern(self, pattern_array, color_mapping, output_path):
        """Создание SVG схемы"""
        height, width = pattern_array.shape[:2]
        svg_width = width * self.cell_size + 200
        svg_height = height * self.cell_size

        dwg = svgwrite.Drawing(output_path, size=(svg_width, svg_height))

        dwg.add(dwg.rect(insert=(0, 0), size=(svg_width, svg_height), fill='white'))

        # Сетка и крестики
        for y in range(height):
            for x in range(width):
                color = pattern_array[y, x]
                color_hex = '#%02x%02x%02x' % tuple(color)

                dwg.add(dwg.rect(
                    insert=(x * self.cell_size, y * self.cell_size),
                    size=(self.cell_size, self.cell_size),
                    fill=color_hex,
                    stroke='lightgray',
                    stroke_width=0.5
                ))

        self._add_grid_lines(dwg, width, height)

        self._add_legend(dwg, color_mapping, width * self.cell_size + 10, height)

        dwg.save()

    def _add_grid_lines(self, dwg, width, height):
        """Добавление счетных линий"""
        for x in range(0, width + 1, self.grid_spacing):
            dwg.add(dwg.line(
                start=(x * self.cell_size, 0),
                end=(x * self.cell_size, height * self.cell_size),
                stroke='black',
                stroke_width=1,
                stroke_dasharray='5,5'
            ))

        for y in range(0, height + 1, self.grid_spacing):
            dwg.add(dwg.line(
                start=(0, y * self.cell_size),
                end=(width * self.cell_size, y * self.cell_size),
                stroke='black',
                stroke_width=1,
                stroke_dasharray='5,5'
            ))

    def _add_legend(self, dwg, color_mapping, start_x, pattern_height):
        """Добавление легенды"""
        legend_y = 20
        item_height = 25

        dwg.add(dwg.text(
            'Легенда:',
            insert=(start_x, legend_y),
            font_size='14',
            font_weight='bold'
        ))

        legend_y += 30

        for code, data in color_mapping.items():
            color_hex = '#%02x%02x%02x' % tuple(data['color'])

            dwg.add(dwg.rect(
                insert=(start_x, legend_y),
                size=(20, 20),
                fill=color_hex,
                stroke='black',
                stroke_width=1
            ))

            dwg.add(dwg.text(
                data['symbol'],
                insert=(start_x + 25, legend_y + 15),
                font_size='12'
            ))

            dwg.add(dwg.text(
                f"DMC {code}",
                insert=(start_x + 45, legend_y + 15),
                font_size='10'
            ))

            dwg.add(dwg.text(
                f"({data['count']} шт.)",
                insert=(start_x + 100, legend_y + 15),
                font_size='10'
            ))

            legend_y += item_height

            if legend_y > pattern_height - 50:
                start_x += 150
                legend_y = 50

    def create_preview_image(self, pattern_array, color_mapping, output_path):
        """Создание PNG превью"""
        height, width = pattern_array.shape[:2]
        img_width = width * 4 + 200
        img_height = height * 4

        image = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(image)

        for y in range(height):
            for x in range(width):
                color = tuple(pattern_array[y, x])
                draw.rectangle([
                    x * 4, y * 4,
                    (x + 1) * 4, (y + 1) * 4
                ], fill=color, outline='lightgray')

        self._add_legend_to_image(draw, color_mapping, width * 4 + 10, height)

        image.save(output_path)

    def _add_legend_to_image(self, draw, color_mapping, start_x, pattern_height):
        """Добавление легенды к изображению"""
        try:
            font = ImageFont.truetype("arial.ttf", 12)
            symbol_font = ImageFont.truetype("arial.ttf", 10)
        except:
            font = ImageFont.load_default()
            symbol_font = ImageFont.load_default()

        legend_y = 20

        draw.text((start_x, legend_y), "Легенда:", fill='black', font=font)
        legend_y += 30

        for code, data in color_mapping.items():
            color = tuple(data['color'])

            draw.rectangle([
                start_x, legend_y,
                start_x + 20, legend_y + 20
            ], fill=color, outline='black')

            draw.text(
                (start_x + 25, legend_y + 5),
                data['symbol'],
                fill='black',
                font=symbol_font
            )

            draw.text(
                (start_x + 45, legend_y + 5),
                f"DMC {code} ({data['count']} шт.)",
                fill='black',
                font=symbol_font
            )

            legend_y += 25