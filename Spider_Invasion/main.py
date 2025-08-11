import pgzrun
import random

# Game constants
WIDTH = 1200
HEIGHT = 800
GRAVITY = 0.8
JUMP_STRENGTH = -15
HERO_SPEED = 4
ENEMY_SPEED = 1.5
GROUND_Y = HEIGHT - 60
PLATFORM_HEIGHT = 150
SPRITE_SIZE = 21

print("Enhanced Platform Game starting...")

# Game state
game_state = {
    'screen': 'title',  # title, game, game_over, win
    'hero_lives': 5,
    'enemies_defeated': 0,
    'total_enemies': 5,
    'game_won': False,
    'current_level': 1
}

# Animation timers
animation_timers = {
    'hero_idle': 0,
    'hero_walk': 0,
    'enemy1_walk': 0,
    'enemy2_walk': 0,
    'enemy3_walk': 0,
    'enemy4_walk': 0,
    'enemy5_walk': 0,
    'yellow_block': 0
}

# Background
bg = Actor('background')

# Hero setup with enhanced properties
hero = Actor('hero_idle')
hero.x = 100
hero.y = GROUND_Y - 30
hero.vel_x = 0
hero.vel_y = 0
hero.on_ground = True
hero.state = 'idle'  # idle, walking, jumping, falling, crouching, damaged
hero.facing_right = True
hero.damage_timer = 0
hero.animation_frame = 0

# Enhanced enemy setup - 5 different enemies
enemies = []

def create_enemy(enemy_id, x_pos, y_pos, patrol_left, patrol_right, speed_multiplier=1.0):
    """Create a new enemy with specified properties"""
    enemy = Actor('enemy1_idle')
    enemy.id = enemy_id
    enemy.x = x_pos
    enemy.y = y_pos
    enemy.vel_x = ENEMY_SPEED * speed_multiplier
    enemy.state = 'walking'
    enemy.alive = True
    enemy.patrol_left = patrol_left
    enemy.patrol_right = patrol_right
    enemy.animation_frame = 0
    enemy.damage_timer = 0
    enemy.speed_multiplier = speed_multiplier
    enemy.hits_taken = 0  # Track hits to determine death
    return enemy

def initialize_enemies():
    """Initialize all 5 enemies in different positions"""
    global enemies
    enemies = []

    # Enemy 1 - Ground level, left side
    enemies.append(create_enemy(1, 300, GROUND_Y - 30, 200, 450, 1.0))

    # Enemy 2 - Ground level, right side
    enemies.append(create_enemy(2, 900, GROUND_Y - 30, 750, 1100, 0.8))

    # Enemy 3 - First platform
    enemies.append(create_enemy(3, 400, GROUND_Y - PLATFORM_HEIGHT - 30, 300, 600, 1.2))

    # Enemy 4 - Second platform
    enemies.append(create_enemy(4, 800, GROUND_Y - (PLATFORM_HEIGHT * 2) - 30, 650, 950, 0.9))

    # Enemy 5 - Third platform (top level)
    enemies.append(create_enemy(5, 600, GROUND_Y - (PLATFORM_HEIGHT * 3) - 30, 450, 750, 1.1))

# Enhanced ground blocks - continuous with 21px spacing
ground_blocks = []
def create_ground_blocks():
    """Create continuous ground blocks with proper spacing"""
    global ground_blocks
    ground_blocks = []

    # Main ground level
    for i in range(0, WIDTH + SPRITE_SIZE, SPRITE_SIZE):
        ground = Actor('ground')
        ground.x = i
        ground.y = GROUND_Y
        ground_blocks.append(ground)

# Platform blocks for multiple levels
platform_blocks = []
def create_platform_blocks():
    """Create multiple platform levels"""
    global platform_blocks
    platform_blocks = []

    # Platform level 1
    for i in range(250, 650, SPRITE_SIZE):
        platform = Actor('ground')
        platform.x = i
        platform.y = GROUND_Y - PLATFORM_HEIGHT
        platform_blocks.append(platform)

    # Platform level 2
    for i in range(600, 1000, SPRITE_SIZE):
        platform = Actor('ground')
        platform.x = i
        platform.y = GROUND_Y - (PLATFORM_HEIGHT * 2)
        platform_blocks.append(platform)

    # Platform level 3 (top)
    for i in range(400, 800, SPRITE_SIZE):
        platform = Actor('ground')
        platform.x = i
        platform.y = GROUND_Y - (PLATFORM_HEIGHT * 3)
        platform_blocks.append(platform)

    # Additional connecting platforms
    for i in range(100, 300, SPRITE_SIZE):
        platform = Actor('ground')
        platform.x = i
        platform.y = GROUND_Y - PLATFORM_HEIGHT
        platform_blocks.append(platform)

    for i in range(850, 1150, SPRITE_SIZE):
        platform = Actor('ground')
        platform.x = i
        platform.y = GROUND_Y - PLATFORM_HEIGHT
        platform_blocks.append(platform)

# Multiple yellow blocks positioned strategically
yellow_blocks = []
def create_yellow_blocks():
    """Create multiple yellow blocks in reachable positions"""
    global yellow_blocks
    yellow_blocks = []

    # Block 1 - Ground level, reachable by jump
    block1 = Actor('yellow_block_deactivated')
    block1.x = 150
    block1.y = GROUND_Y - 80
    block1.activated = False
    block1.activation_timer = 0
    yellow_blocks.append(block1)

    # Block 2 - Above first platform
    block2 = Actor('yellow_block_deactivated')
    block2.x = 450
    block2.y = GROUND_Y - PLATFORM_HEIGHT - 50
    block2.activated = False
    block2.activation_timer = 0
    yellow_blocks.append(block2)

    # Block 3 - Between platforms
    block3 = Actor('yellow_block_deactivated')
    block3.x = 750
    block3.y = GROUND_Y - PLATFORM_HEIGHT - 80
    block3.activated = False
    block3.activation_timer = 0
    yellow_blocks.append(block3)

    # Block 4 - Above second platform
    block4 = Actor('yellow_block_deactivated')
    block4.x = 850
    block4.y = GROUND_Y - (PLATFORM_HEIGHT * 2) - 50
    block4.activated = False
    block4.activation_timer = 0
    yellow_blocks.append(block4)

    # Block 5 - Top level
    block5 = Actor('yellow_block_deactivated')
    block5.x = 600
    block5.y = GROUND_Y - (PLATFORM_HEIGHT * 3) - 50
    block5.activated = False
    block5.activation_timer = 0
    yellow_blocks.append(block5)

def update_hero_animation():
    """Enhanced hero animation with continuous movement"""
    global animation_timers

    if hero.damage_timer > 0:
        hero.image = 'hero_damage'
        hero.damage_timer -= 1
        return

    if hero.state == 'idle':
        animation_timers['hero_idle'] += 1
        if animation_timers['hero_idle'] >= 25:
            animation_timers['hero_idle'] = 0
            hero.animation_frame = (hero.animation_frame + 1) % 3
            if hero.animation_frame == 0:
                hero.image = 'hero_idle'
            elif hero.animation_frame == 1:
                hero.image = 'hero_idle_2'
            else:
                hero.image = 'hero_idle'

    elif hero.state == 'walking':
        animation_timers['hero_walk'] += 1
        if animation_timers['hero_walk'] >= 8:
            animation_timers['hero_walk'] = 0
            hero.animation_frame = (hero.animation_frame + 1) % 4
            if hero.animation_frame == 0:
                hero.image = 'hero_walk_1'
            elif hero.animation_frame == 1:
                hero.image = 'hero_walk_2'
            elif hero.animation_frame == 2:
                hero.image = 'hero_walk_1'
            else:
                hero.image = 'hero_idle'

    elif hero.state == 'jumping':
        hero.image = 'hero_jump'
    elif hero.state == 'falling':
        hero.image = 'hero_fall'
    elif hero.state == 'crouching':
        hero.image = 'hero_crouch'

def update_enemy_animations():
    """Enhanced enemy animations for all 5 enemies"""
    for enemy in enemies:
        if not enemy.alive:
            if enemy.state == 'death':
                enemy.image = 'enemy1_death'
            continue

        timer_key = f'enemy{enemy.id}_walk'

        # Handle damage timer - show damage sprite briefly
        if enemy.damage_timer > 0:
            enemy.image = 'enemy1_damage'
            enemy.damage_timer -= 1
            if enemy.damage_timer == 0:
                if enemy.hits_taken >= 2:
                    enemy.state = 'death'
                    enemy.alive = False
                    enemy.image = 'enemy1_death'
                    # Play explosion sound when enemy dies
                    try:
                        sounds.explosion.play()
                    except:
                        pass
                else:
                    enemy.state = 'walking'
            continue

        # Normal walking animation
        if enemy.state == 'walking':
            animation_timers[timer_key] += 1
            animation_speed = int(15 / enemy.speed_multiplier)

            if animation_timers[timer_key] >= animation_speed:
                animation_timers[timer_key] = 0
                enemy.animation_frame = (enemy.animation_frame + 1) % 3

                if enemy.animation_frame == 0:
                    enemy.image = 'enemy1_idle'
                elif enemy.animation_frame == 1:
                    enemy.image = 'enemy1_walk1'
                else:
                    enemy.image = 'enemy1_walk2'

def update_yellow_blocks():
    """Update all yellow blocks with proper state management"""
    for block in yellow_blocks:
        if block.activated:
            block.image = 'yellow_block_activated'
            block.activation_timer -= 1
            if block.activation_timer <= 0:
                block.activated = False
                block.image = 'yellow_block_deactivated'
        else:
            block.image = 'yellow_block_deactivated'

def update_hero_physics():
    """Enhanced hero physics with WASD and arrow key support"""
    hero.vel_x = 0

    # Input handling - Support both arrow keys and WASD
    left_pressed = keyboard.left or keyboard.a
    right_pressed = keyboard.right or keyboard.d
    down_pressed = keyboard.down or keyboard.s
    jump_pressed = keyboard.space or keyboard.w

    if left_pressed:
        hero.vel_x = -HERO_SPEED
        hero.facing_right = False
        if hero.on_ground:
            hero.state = 'walking'
    elif right_pressed:
        hero.vel_x = HERO_SPEED
        hero.facing_right = True
        if hero.on_ground:
            hero.state = 'walking'
    else:
        if hero.on_ground:
            hero.state = 'idle'

    if down_pressed and hero.on_ground:
        hero.state = 'crouching'
        hero.vel_x = 0

    if jump_pressed and hero.on_ground:
        hero.vel_y = JUMP_STRENGTH
        hero.on_ground = False
        hero.state = 'jumping'
        try:
            sounds.jump.play()
        except:
            pass

    # Apply gravity
    if not hero.on_ground:
        hero.vel_y += GRAVITY
        if hero.vel_y > 0:
            hero.state = 'falling'

    # Update position
    hero.x += hero.vel_x
    hero.y += hero.vel_y

    # Enhanced collision detection with platforms
    hero.on_ground = False

    # Check ground collision
    if hero.y >= GROUND_Y - 30:
        hero.y = GROUND_Y - 30
        hero.vel_y = 0
        hero.on_ground = True

    # Check platform collisions
    for platform in platform_blocks:
        if (hero.x + 15 > platform.x - 10 and hero.x - 15 < platform.x + 10 and
            hero.y + 20 >= platform.y - 10 and hero.y + 20 <= platform.y + 10 and
            hero.vel_y >= 0):
            hero.y = platform.y - 30
            hero.vel_y = 0
            hero.on_ground = True
            break

    # Screen bounds
    if hero.x < 15:
        hero.x = 15
    elif hero.x > WIDTH - 15:
        hero.x = WIDTH - 15

def update_enemy_ai():
    """Enhanced AI for all 5 enemies with different behaviors"""
    for enemy in enemies:
        if not enemy.alive:
            continue

        # Don't move during damage state
        if enemy.damage_timer > 0:
            continue

        if enemy.state == 'walking':
            enemy.x += enemy.vel_x

            # Patrol boundaries with different patterns per enemy
            if enemy.x <= enemy.patrol_left or enemy.x >= enemy.patrol_right:
                enemy.vel_x *= -1

            # Platform-aware positioning for elevated enemies
            target_y = GROUND_Y - 30  # Default ground level

            if enemy.id == 3:  # First platform
                target_y = GROUND_Y - PLATFORM_HEIGHT - 30
            elif enemy.id == 4:  # Second platform
                target_y = GROUND_Y - (PLATFORM_HEIGHT * 2) - 30
            elif enemy.id == 5:  # Third platform
                target_y = GROUND_Y - (PLATFORM_HEIGHT * 3) - 30

            # Snap to correct platform level
            if abs(enemy.y - target_y) > 5:
                enemy.y = target_y

def check_collisions():
    """Enhanced collision detection for multiple enemies and blocks"""
    global game_state

    # Hero-Enemy collisions
    for enemy in enemies:
        if not enemy.alive:
            continue

        # Skip collision during damage immunity
        if hero.damage_timer > 0 or enemy.damage_timer > 0:
            continue

        if hero.colliderect(enemy):
            # Check if hero stomps enemy from above (hero must be above and falling/jumping)
            if hero.y < enemy.y - 10 and hero.vel_y >= 0:
                # Hero successfully stomps enemy
                enemy.hits_taken += 1
                enemy.damage_timer = 15  # Brief damage display (0.25 seconds)
                enemy.state = 'damaged'

                # Bounce hero up slightly
                hero.vel_y = -8

                # Check if enemy should die after 2 hits
                if enemy.hits_taken >= 2:
                    # Enemy will die after damage timer expires
                    pass  # Death is handled in update_enemy_animations()

            else:
                # Hero takes damage from side/below collision
                hero.damage_timer = 30  # 0.5 seconds immunity
                game_state['hero_lives'] -= 1

                try:
                    sounds.hurt.play()
                except:
                    pass

                # Apply knockback to hero
                if hero.x < enemy.x:
                    hero.vel_x = -3
                else:
                    hero.vel_x = 3

                if game_state['hero_lives'] <= 0:
                    game_state['screen'] = 'game_over'
                    try:
                        sounds.lose.play()
                    except:
                        pass

    # Count alive enemies and check win condition
    alive_enemies = sum(1 for enemy in enemies if enemy.alive)
    game_state['enemies_defeated'] = game_state['total_enemies'] - alive_enemies

    if alive_enemies == 0 and not game_state['game_won']:
        game_state['game_won'] = True
        game_state['screen'] = 'win'
        try:
            sounds.win.play()
        except:
            pass

    # Hero-Yellow Block collisions (hit from below)
    for block in yellow_blocks:
        if hero.colliderect(block):
            # Check if hero hits block from below (hero is below block and moving upward)
            if hero.y > block.y + 10 and hero.vel_y < 0:
                # Activate the block
                if not block.activated:
                    block.activated = True
                    block.activation_timer = 60  # Stay activated for 1 second
                    block.image = 'yellow_block_activated'

                # Stop hero's upward movement
                hero.vel_y = 0

def draw_title_screen():
    """Enhanced title screen with updated controls"""
    bg.draw()
    screen.draw.text("ENHANCED PLATFORM ADVENTURE", center=(WIDTH//2, 180),
                     fontsize=50, color="white")
    screen.draw.text("Defeat all 5 enemies to win!", center=(WIDTH//2, 250),
                     fontsize=30, color="yellow")
    screen.draw.text("Press ENTER to Start", center=(WIDTH//2, 320),
                     fontsize=30, color="lightgreen")
    screen.draw.text("Arrow Keys or WASD to Move, SPACE/W to Jump, DOWN/S to Crouch",
                     center=(WIDTH//2, 370), fontsize=20, color="lightgray")
    screen.draw.text("Jump on enemies to defeat them!",
                     center=(WIDTH//2, 400), fontsize=20, color="orange")

def draw_game_screen():
    """Enhanced game screen with multiple levels"""
    bg.draw()

    # Draw ground blocks
    for ground in ground_blocks:
        ground.draw()

    # Draw platform blocks
    for platform in platform_blocks:
        platform.draw()

    # Draw hero
    hero.draw()

    # Draw all enemies (alive or in death state)
    for enemy in enemies:
        if enemy.alive or enemy.state == 'death':
            enemy.draw()

    # Draw all yellow blocks
    for block in yellow_blocks:
        block.draw()

    # Enhanced UI
    screen.draw.text(f"Lives: {game_state['hero_lives']}", (20, 20),
                     fontsize=30, color="red")
    screen.draw.text(f"Enemies Defeated: {game_state['enemies_defeated']}/{game_state['total_enemies']}",
                     (20, 60), fontsize=25, color="blue")
    screen.draw.text("Controls: WASD or Arrow Keys, SPACE/W to Jump", (20, 100),
                     fontsize=20, color="yellow")

def draw_game_over_screen():
    """Enhanced game over screen"""
    bg.draw()
    screen.draw.text("GAME OVER", center=(WIDTH//2, 300),
                     fontsize=60, color="red")
    screen.draw.text(f"You defeated {game_state['enemies_defeated']} out of {game_state['total_enemies']} enemies",
                     center=(WIDTH//2, 370), fontsize=25, color="white")
    screen.draw.text("Press R to Restart", center=(WIDTH//2, 420),
                     fontsize=30, color="lightgreen")

def draw_win_screen():
    """Enhanced victory screen"""
    bg.draw()
    screen.draw.text("VICTORY!", center=(WIDTH//2, 280),
                     fontsize=60, color="gold")
    screen.draw.text("You defeated all enemies!", center=(WIDTH//2, 350),
                     fontsize=30, color="white")
    screen.draw.text("Platform Master Achievement Unlocked!", center=(WIDTH//2, 390),
                     fontsize=25, color="lightblue")
    screen.draw.text("Press R to Play Again", center=(WIDTH//2, 440),
                     fontsize=25, color="lightgray")

def draw():
    """Main draw function"""
    try:
        if game_state['screen'] == 'title':
            draw_title_screen()
        elif game_state['screen'] == 'game':
            draw_game_screen()
        elif game_state['screen'] == 'game_over':
            draw_game_over_screen()
        elif game_state['screen'] == 'win':
            draw_win_screen()
    except Exception as e:
        print(f"Draw error: {e}")
        screen.fill("black")
        screen.draw.text("ERROR - Press ENTER", center=(WIDTH//2, HEIGHT//2), color="white")

def update():
    """Main update function"""
    try:
        if game_state['screen'] == 'game':
            update_hero_physics()
            update_enemy_ai()
            check_collisions()

            # Update all animations
            update_hero_animation()
            update_enemy_animations()
            update_yellow_blocks()
    except Exception as e:
        print(f"Update error: {e}")

def on_key_down(key):
    """Enhanced key handling"""
    print(f"Key pressed: {key}")

    try:
        if game_state['screen'] == 'title':
            if key == keys.RETURN or key == keys.ENTER:
                print("Starting enhanced game...")
                start_game()

        elif game_state['screen'] == 'game_over' or game_state['screen'] == 'win':
            if key == keys.R:
                print("Restarting enhanced game...")
                restart_game()

    except Exception as e:
        print(f"Key handler error: {e}")

def start_game():
    """Start enhanced game with all improvements"""
    global hero

    print("Setting up enhanced game...")

    try:
        game_state['screen'] = 'game'
        game_state['hero_lives'] = 5
        game_state['enemies_defeated'] = 0
        game_state['game_won'] = False

        # Reset hero
        hero.x = 100
        hero.y = GROUND_Y - 30
        hero.vel_x = 0
        hero.vel_y = 0
        hero.on_ground = True
        hero.state = 'idle'
        hero.damage_timer = 0
        hero.animation_frame = 0
        hero.image = 'hero_idle'

        # Initialize all game objects
        initialize_enemies()
        create_ground_blocks()
        create_platform_blocks()
        create_yellow_blocks()

        # Reset animation timers
        for key in animation_timers:
            animation_timers[key] = 0

        print("Enhanced game setup complete!")

    except Exception as e:
        print(f"Game start error: {e}")

def restart_game():
    """Restart the enhanced game"""
    start_game()

# Initialize everything
try:
    print("Trying to play title music...")
    sounds.title_music.play()
    print("Music started!")
except Exception as e:
    print(f"Sound not available: {e}")

print("Enhanced Platform Game loaded! Press ENTER to play")