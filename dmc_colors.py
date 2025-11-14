DMC_COLORS = {
    'white': {'rgb': (255, 255, 255), 'code': 'BLANC'},
    'ecru': {'rgb': (240, 234, 218), 'code': 'ECRU'},
    'black': {'rgb': (0, 0, 0), 'code': '310'},
    'red': {'rgb': (188, 32, 68), 'code': '321'},
    'blue': {'rgb': (0, 85, 155), 'code': '798'},
    'green': {'rgb': (32, 120, 70), 'code': '469'},
    'yellow': {'rgb': (249, 222, 26), 'code': '444'},
    'orange': {'rgb': (237, 136, 73), 'code': '742'},
    'purple': {'rgb': (146, 81, 145), 'code': '550'},
    'pink': {'rgb': (234, 147, 175), 'code': '605'},
    'brown': {'rgb': (136, 84, 54), 'code': '433'},
    'gray': {'rgb': (142, 142, 142), 'code': '317'},
    'light_blue': {'rgb': (167, 219, 233), 'code': '775'},
    'light_green': {'rgb': (184, 210, 143), 'code': '772'},
    'light_yellow': {'rgb': (252, 244, 164), 'code': '745'},
    'light_pink': {'rgb': (249, 202, 212), 'code': '604'},
    'dark_red': {'rgb': (151, 32, 68), 'code': '816'},
    'dark_blue': {'rgb': (0, 57, 111), 'code': '312'},
    'dark_green': {'rgb': (21, 86, 51), 'code': '890'},
    'dark_brown': {'rgb': (99, 64, 42), 'code': '801'}
}

def get_dmc_colors_list():
    colors = []
    codes = []
    for name, data in DMC_COLORS.items():
        colors.append(data['rgb'])
        codes.append(data['code'])
    return colors, codes