#!/usr/bin/env python3
"""Writes the batch specs (one JSON per video) into /root/durell/specs/.
Each shot carries its own text; text spans the shot. Shot lengths are whole beats of the song."""
import json, os

PINK, YEL, WHITE = '#FF2E88', '#FFD23F', '#FFFFFF'
MUS = '/root/durell/mus/'
OUT = '/root/durell/out/batch'
os.makedirs('/root/durell/specs', exist_ok=True)


def M(t, size=88, c=WHITE):
    return {'text': t, 'font': 'mont', 'size': size, 'color': c}


def P(t, size=96):
    return M(t, size, PINK)


def A(t, size=190, c=PINK):
    return {'text': t, 'font': 'anton', 'size': size, 'color': c, 'gap': 10}


def video(name, song, start, bpm, shots, y=1230):
    beat = 60.0 / bpm
    sp = {'name': name, 'out_dir': OUT, 'out_name': name, 'reuse': True,
          'audio': {'src': song, 'start': start, 'fade_out': 1.0}, 'shots': [], 'texts': []}
    t = 0.0
    for sh in shots:
        sh = dict(sh)
        lines = sh.pop('text', None)
        ty = sh.pop('y', y)
        if 'beats' in sh:
            sh['dur'] = round(sh.pop('beats') * beat, 3)
        sh['dur'] = round(round(sh['dur'] * 30) / 30, 4)
        sp['shots'].append(sh)
        if lines:
            sp['texts'].append({'t0': round(t, 3), 't1': round(t + sh['dur'], 3), 'y': ty, 'lines': lines})
        t += sh['dur']
    sp['total'] = round(t, 2)
    json.dump(sp, open(f'/root/durell/specs/{name}.json', 'w'), indent=1)
    print(name, sp['total'])


# 1. First Zumba class (total beginners). Happy, 161.5 bpm.
video('01_first_zumba_class', MUS + 'happy.mp3', 0.07, 161.5, [
    dict(src='IMG_2805.MOV', ss=37.6, cx=0.5, beats=8, text=[M('POV: your first'), P('Zumba class', 110)]),
    dict(src='IMG_2806.MOV', ss=70, beats=6, text=[M("You don't know"), M('a single step')]),
    dict(src='IMG_2806.MOV', ss=120, beats=6, text=[M('Nobody cares'), P("(they're lost too)", 80)]),
    dict(src='IMG_2806.MOV', ss=100, zoom=1.3, beats=6, text=[M('You just follow'), P('my lead')]),
    dict(src='IMG_7724.MOV', ss=60, hlg=False, beats=6, text=[M('By the third song'), M('you stop thinking')]),
    dict(src='IMG_1575.MOV', ss=37, cx=0.5, beats=6, text=[P('and start dancing', 92)]),
    dict(src='IMG_1798.MOV', ss=0, beats=8, cx=0.4, y=300, text=[M('You leave sweaty'), P('and smiling')]),
    dict(src='IMG_2806.MOV', ss=150, beats=8, text=[M('First class?'), A('DM ME ZUMBA', 150)]),
])

# 2. Deadlift checklist (prospective PT clients). Instrumental beat 95.7 bpm, first beat 1.32.
video('02_deadlift_checklist', '/root/durell/music1.mp3', 1.32, 95.7, [
    dict(src='IMG_1753.MOV', ss=8, beats=5, text=[M('Deadlifts hurt'), M('your back?'), P('Check these 4 things', 84)]),
    dict(src='IMG_1753.MOV', ss=20, beats=5, text=[A('1', 170), M('Bar over mid-foot')]),
    dict(src='IMG_6400.MOV', ss=17, zoom=1.3, cy=0.45, beats=5, y=1440, text=[A('2', 170), M('Brace before'), M('you pull')]),
    dict(src='IMG_6289.MOV', ss=30, zoom=1.2, cx=0.6, beats=5, y=1440, text=[A('3', 170), M('Push the floor away')]),
    dict(src='IMG_1753.MOV', ss=48, beats=5, text=[A('4', 170), M('Squeeze your glutes'), M("don't lean back")]),
    dict(src='IMG_1753.MOV', ss=54.3, beats=6, text=[M('Want me to check yours?'), A('DM ME FORM', 150)]),
])

# 3. 30-minute session (busy professionals). Believer, 123 bpm.
video('03_30_minute_session', MUS + 'believer.mp3', 0.07, 123, [
    dict(src='IMG_1756.MOV', ss=15, beats=6, text=[M('No time for'), P('1-hour workouts?')]),
    dict(src='IMG_1113.MOV', ss=10, beats=5, text=[M('Try 30 minutes', 72), A('SQUAT JUMPS', 160), M('3 x 12', 72)]),
    dict(src='IMG_5551.MOV', ss=15, beats=5, text=[A('LUNGES', 170), M('3 x 10 each leg', 72)]),
    dict(src='IMG_5742.MOV', ss=10, beats=5, text=[A('SHOULDER PRESS', 150), M('3 x 10', 72)]),
    dict(src='IMG_2457.MOV', ss=14, beats=5, text=[A('FINISHER', 170), M('until the timer stops', 72)]),
    dict(src='IMG_5584.MOV', ss=15, beats=6, text=[M('2 to 3 times a week'), P('is enough to get stronger', 88)]),
    dict(src='IMG_0757.MOV', ss=25.7, beats=5, text=[M('In person in Tampa'), A('DM ME START', 150)]),
])

# 4. What you need for my Zumba class (people who think they can't dance). Uptown Funk 117.5 bpm.
video('04_what_you_need_zumba', MUS + 'uptownfunk.mp3', 0.09, 117.5, [
    dict(src='IMG_2806.MOV', ss=130, zoom=1.2, beats=6, text=[M('What you need'), M('for my'), P('Zumba class', 110)]),
    dict(src='IMG_2806.MOV', ss=44, beats=5, text=[A('1', 170), M('Sneakers')]),
    dict(src='IMG_7724.MOV', ss=120, hlg=False, beats=5, text=[A('2', 170), M('Water')]),
    dict(src='IMG_1575.MOV', ss=75, cx=0.5, beats=5, text=[A('3', 170), M('The will to show up')]),
    dict(src='IMG_2805.MOV', ss=86, cx=0.5, beats=6, text=[M('No dance experience'), M('No fitness level'), P("That's it")]),
    dict(src='IMG_2806.MOV', ss=175, beats=6, text=[M("Tampa's most"), A('FUN WORKOUT', 150)]),
    dict(src='IMG_2805.MOV', ss=70, cx=0.5, beats=6, text=[M('See you on the floor'), A('DM ME ZUMBA', 150)]),
])

# 5. Day in my life (personality, the person behind the coach). Can't Stop The Feeling 112.3 bpm.
video('05_day_in_my_life', MUS + 'cantstop.mp3', 0.09, 112.3, [
    dict(src='IMG_0758.MOV', ss=0.8, beats=6, text=[M('A day as a'), P('trainer + Zumba'), P('instructor')]),
    dict(src='IMG_1485.MOV', ss=15, beats=5, text=[M('First'), P('my own training')]),
    dict(src='IMG_2976.MOV', ss=20, beats=4, text=[M('No skipping arms', 80)]),
    dict(src='IMG_2156.MOV', ss=4.5, beats=5, text=[M('Then'), P('my clients')]),
    dict(src='IMG_2806.MOV', ss=190, beats=5, text=[M('At night'), P('Zumba')]),
    dict(src='IMG_2806.MOV', ss=219, beats=5, text=[M('Best job'), P('in the world')]),
    dict(src='IMG_1756.MOV', ss=39, beats=4, text=[M('Follow the journey', 80)]),
])

# 6. Leg day (gym-goers, save-worthy). Remember The Name 112.3 bpm.
video('06_leg_day', MUS + 'remember.mp3', 0.09, 112.3, [
    dict(src='IMG_6041.MOV', ss=2.5, beats=6, text=[M('My leg day'), P('in 5 moves')]),
    dict(src='IMG_5543.MOV', ss=8, beats=5, text=[A('LEG PRESS', 170), M('4 x 10', 72)]),
    dict(src='IMG_1554.MOV', ss=25, beats=5, text=[A('DB LUNGES', 170), M('3 x 12 each leg', 72)]),
    dict(src='IMG_0118.MOV', ss=6, beats=5, text=[A('LEG EXTENSION', 150), M('3 x 15', 72)]),
    dict(src='IMG_3115.MOV', ss=35, beats=5, text=[A('DB RDL', 170), M('3 x 10 slow down', 72)]),
    dict(src='IMG_6042.MOV', ss=1, beats=5, y=1520, text=[A('HACK SQUAT', 170), M('4 x 8', 72)]),
    dict(src='IMG_0681.MOV', ss=26, beats=5, text=[M('Save this'), P('for leg day')]),
])

# 7. Upper body (gym-goers). POWER 152 bpm.
video('07_upper_body', MUS + 'power.mp3', 0.09, 152, [
    dict(src='IMG_1760.MOV', ss=6, beats=10, text=[M('Upper body day'), P('in 5 moves')]),
    dict(src='IMG_1755.MOV', ss=12, beats=8, text=[A('BENCH PRESS', 170), M('4 x 8', 72)]),
    dict(src='IMG_3200.MOV', ss=6, beats=8, text=[A('INCLINE PRESS', 150), M('3 x 12', 72)]),
    dict(src='IMG_1760.MOV', ss=20, beats=8, text=[A('LAT PULLDOWN', 160), M('3 x 12', 72)]),
    dict(src='IMG_3533.MOV', ss=2.5, beats=8, text=[A('DB SHOULDER PRESS', 135), M('4 x 10', 72)]),
    dict(src='IMG_6498.MOV', ss=1.5, beats=8, y=1520, text=[A('DB PULLOVER', 170), M('3 x 12', 72)]),
    dict(src='IMG_1760.MOV', ss=28, beats=10, text=[M('Want a plan like this?'), A('DM ME PLAN', 150)]),
])

# 8. Why people quit (people who always fall off). Good Feeling 129.2 bpm.
video('08_why_people_quit', MUS + 'goodfeeling.mp3', 0.07, 129.2, [
    dict(src='IMG_6289.MOV', ss=28, zoom=1.2, cx=0.6, beats=7, y=1440, text=[M('Most people quit'), P('by February', 110)]),
    dict(src='IMG_2156.MOV', ss=13, beats=6, text=[M("Not because"), M("they're lazy")]),
    dict(src='IMG_6402.MOV', ss=1.5, beats=6, text=[M('Because they'), P('train alone')]),
    dict(src='IMG_5756.MOV', ss=10, beats=6, text=[M('No plan'), M('No one checking in')]),
    dict(src='IMG_6289.MOV', ss=85.5, zoom=1.2, cx=0.6, beats=6, text=[M('Get someone'), P('in your corner')]),
    dict(src='IMG_2263.MOV', ss=7, beats=8, text=[M('1-1 training in Tampa'), A('DM ME TRAIN', 150)]),
])

# 9. Bring a friend (friend groups, couples, moms). I Gotta Feeling 129.2 bpm.
video('09_bring_a_friend', MUS + 'gottafeeling.mp3', 0.07, 129.2, [
    dict(src='IMG_4639.MOV', ss=0.5, beats=7, text=[M('Tag the friend'), P("who's coming with you", 84)]),
    dict(src='IMG_7724.MOV', ss=95, hlg=False, beats=5, text=[A('MOMS NIGHT OUT', 150, WHITE)]),
    dict(src='IMG_7724.MOV', ss=30, hlg=False, beats=5, text=[A('COUPLES', 170, WHITE)]),
    dict(src='IMG_2806.MOV', ss=60, zoom=1.2, beats=5, text=[A('COWORKERS', 170, WHITE)]),
    dict(src='IMG_2806.MOV', ss=160, beats=5, text=[A('THE WHOLE', 150, WHITE), A('GROUP CHAT', 150)]),
    dict(src='IMG_1798.MOV', ss=0, cx=0.4, beats=8, y=300, text=[M('Sweat together'), P('laugh together')]),
])

# 10. God first (personal brand, motivation). Hall of Fame 112.3 bpm, vocals 1.1.
video('10_god_first', MUS + 'halloffame.mp3', 1.07, 112.3, [
    dict(src='IMG_6510.MOV', ss=3.0, beats=8, text=[M('The secret to'), M('getting ahead'), P('is getting started', 96)]),
    dict(src='IMG_6309.MOV', ss=12, beats=6, text=[A('TRAINER', 200, WHITE)]),
    dict(src='IMG_2806.MOV', ss=205, beats=6, text=[A('INSTRUCTOR', 190, WHITE)]),
    dict(src='IMG_1752.MOV', ss=15.5, beats=6, text=[A('GOD FIRST', 200)]),
    dict(src='IMG_6400.MOV', ss=28, zoom=1.3, cy=0.45, beats=6, y=1440, text=[M('Every rep', 110)]),
    dict(src='IMG_7724.MOV', ss=180, hlg=False, beats=6, text=[M('Every class', 110)]),
    dict(src='IMG_2156.MOV', ss=14, beats=5, text=[M('Every client', 110)]),
    dict(src='IMG_2958.MOV', ss=10, beats=8, text=[M('Start today'), P('Follow the journey')]),
])
