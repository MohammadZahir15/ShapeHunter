import pygame
HOST = '127.0.0.1'
PORT = 8084

ORANGE=(255,165,0)
RED=(255,0,0)
YELLOW=(255,255,0)
GREEN=(0,255,0)
BLUE=(0,0,155)
BLACK=(0,0,0)
PURPLE=(119,0,200)
WHITE=(255,255,255)


MSG_WAITING='waiting'
DISCONNECT='disconnect'
START_GAME = "START"
MSG_ERROR='ERROR'
MSG_SET_DEFAULT='default'
MSG_GAME_STATE = "GAME_STATE"
MSG_CLICK = "CLICK"
MSG_CREATE_GAME = "create_game"
MSG_JOIN_GAME = "join_game"
MSG_START_GAME = "start_game"
MSG_GAME_OVER = "GAME_OVER"
MSG_REPLAY = "REPLAY"
MSG_LOBBY_INFO = "LOBBY_INFO"
MSG_SPECTATOR_JOIN = "SPECTATOR_JOIN"

MENU='menu'
MAIN_GAME='main_game'
LOBBY="lobby"
RESULT='result'

SHAPE_CIRCLE = "circle"
SHAPE_SHIELD = "shield"
SHAPE_ICE = "ice"
SHAPE_ILLUSION = "illusion"


SCREEN_WIDTH = 600
SCREEN_HEIGHT = 800
BARS_HEIGHT = 200
SHAPE_RADIUS = 30
MAX_PLAYERS = 4
STAMINA_REGEN_RATE = 10  # per 2 seconds
STRESS_DECREASE_RATE = 10  # per 2 seconds when stamina high
SHIELD_DURATION = 5  # seconds
ICE_DURATION = 3  # seconds
GAME_DURATION = 90  # seconds (default)



#empty spaces for shapes
all_spaces=set()
for x in range (SHAPE_RADIUS , SCREEN_WIDTH - SHAPE_RADIUS,SHAPE_RADIUS*2):
    for y in range (SHAPE_RADIUS+ BARS_HEIGHT , SCREEN_HEIGHT - SHAPE_RADIUS,SHAPE_RADIUS*2):
        all_spaces.add((x,y))

# random scores with different possibility
SCORES=(-3,-2,-1,1,1,1,1,2,2,2,2,3,4,5,6)# 3/15 negative, 8/15 low and 4/15 high

