import math
import os
import random
import sys

import pygame as pg


WIDTH, HEIGHT = 1100, 650

# 矢印キーと移動量（横、縦）の対応
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (5, 0),
}

os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """横・縦の順に、Rect全体が画面内ならTrueを返す。"""
    inside_x = 0 <= obj_rct.left and obj_rct.right <= WIDTH
    inside_y = 0 <= obj_rct.top and obj_rct.bottom <= HEIGHT
    return inside_x, inside_y


def game_over(screen: pg.Surface) -> None:
    """画面を暗くし、泣いているこうかとんとGame Overを5秒間表示する。"""
    overlay = pg.Surface(screen.get_size())
    overlay.fill((0, 0, 0))
    overlay.set_alpha(200)
    screen.blit(overlay, (0, 0))

    text = pg.font.Font(None, 80).render("Game Over", True, (255, 255, 255))
    crying_img = pg.image.load("fig/8.png").convert_alpha()

    center_x, center_y = screen.get_rect().center
    screen.blit(crying_img, crying_img.get_rect(center=(center_x, center_y - 70)))
    screen.blit(text, text.get_rect(center=(center_x, center_y + 30)))
    pg.display.update()
    pg.time.wait(5000)


def make_bomb_levels() -> tuple[list[pg.Surface], list[int]]:
    """10段階の爆弾画像と、それぞれに対応する速度倍率を返す。"""
    images = []
    speed_multipliers = []

    for level in range(1, 11):
        radius = 10 * level
        image = pg.Surface((radius * 2, radius * 2))
        pg.draw.circle(image, (255, 0, 0), (radius, radius), radius)
        image.set_colorkey((0, 0, 0))
        images.append(image)
        speed_multipliers.append(level)

    return images, speed_multipliers


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """移動量ごとに、進行方向を向いたこうかとんの画像を返す。"""
    left = pg.image.load("fig/3.png").convert_alpha()
    right = pg.transform.flip(left, True, False)
    directions = {
        (0, 0): (left, 0),
        (-5, 0): (left, 0),
        (-5, -5): (left, -45),
        (-5, 5): (left, 45),
        (5, 0): (right, 0),
        (5, -5): (right, 45),
        (5, 5): (right, -45),
        (0, -5): (right, 90),
        (0, 5): (right, -90),
    }
    return {
        movement: pg.transform.rotozoom(image, angle, 0.9)
        for movement, (image, angle) in directions.items()
    }


def chase_direction(
    org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]
) -> tuple[float, float]:
    """距離300未満なら現在の速度を保ち、それ以外では相手に向かう速度を返す。"""
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    distance = math.hypot(dx, dy)
    if distance < 300:
        return current_xy

    scale = math.sqrt(50) / distance
    return dx * scale, dy * scale


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    screen_rct = screen.get_rect()
    bg_img = pg.image.load("fig/pg_bg.jpg")

    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect(center=(300, 200))

    bomb_images, bomb_speeds = make_bomb_levels()  # 開始時に10段階分を用意する
    bb_rct = bomb_images[0].get_rect(
        center=(
            random.randint(10, WIDTH - 10),
            random.randint(10, HEIGHT - 10),
        )
    )
    vx, vy = 5.0, 5.0

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

        screen.blit(bg_img, (0, 0))

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, (dx, dy) in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += dx
                sum_mv[1] += dy

        next_img = kk_imgs[tuple(sum_mv)]  # 合計移動量から向きを選ぶ
        next_rect = next_img.get_rect(center=kk_rct.center)
        next_rect.move_ip(sum_mv)
        if all(check_bound(next_rect)):
            kk_img, kk_rct = next_img, next_rect
        screen.blit(kk_img, kk_rct)

        level = min(tmr // 100, len(bomb_images) - 1)  # 100フレームごとに段階を上げる
        bb_img = bomb_images[level]
        bb_rct = bb_img.get_rect(center=bb_rct.center)  # 中心を保って判定範囲も拡大する
        speed = bomb_speeds[level]
        vx, vy = chase_direction(bb_rct, kk_rct, (vx, vy))
        bb_rct.move_ip(vx * speed, vy * speed)

        inside_x, inside_y = check_bound(bb_rct)
        if not inside_x:
            vx = -vx
        if not inside_y:
            vy = -vy
        bb_rct.clamp_ip(screen_rct)

        if kk_rct.colliderect(bb_rct):
            game_over(screen)
            return

        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()