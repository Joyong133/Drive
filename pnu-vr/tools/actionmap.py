#!/usr/bin/env python3
"""컨트롤러 버튼 연결표(godot/openxr_action_map.tres)를 만든다. 앱이 쓰는 동작만 담는다.
안 쓰는 동작(손바닥 자세 등)을 넣어 두면, 그 경로를 모르는 기기가 그 컨트롤러의 연결 전체를 거절한다.
엔진은 자세 동작 grip_pose, aim_pose 를 노드에서는 grip, aim 이라는 이름으로 준다(player.gd)."""
import os
H = ('/user/hand/left', '/user/hand/right'); BOOL, FLOAT, VEC2, POSE, HAPTIC = range(5)
ACT = dict(trigger=FLOAT, grip_click=BOOL, primary=VEC2, primary_click=BOOL, ax_button=BOOL, menu_button=BOOL, grip_pose=POSE, aim_pose=POSE, haptic=HAPTIC)
both = lambda p: [f'{h}/{p}' for h in H]
MAP = {
    'oculus/touch_controller': dict(trigger=both('input/trigger/value'), grip_click=both('input/squeeze/value'), primary=both('input/thumbstick'), primary_click=both('input/thumbstick/click'), ax_button=[f'{H[0]}/input/x/click', f'{H[1]}/input/a/click'], menu_button=[f'{H[0]}/input/menu/click'], grip_pose=both('input/grip/pose'), aim_pose=both('input/aim/pose'), haptic=both('output/haptic')),
    'khr/simple_controller': dict(trigger=both('input/select/click'), ax_button=both('input/menu/click'), grip_pose=both('input/grip/pose'), aim_pose=both('input/aim/pose'), haptic=both('output/haptic')),
}
o = ['[gd_resource type="OpenXRActionMap" format=3 uid="uid://cixavdwvir6xq"]', '']
for n, t in ACT.items(): o += [f'[sub_resource type="OpenXRAction" id="a_{n}"]', f'resource_name = "{n}"', f'localized_name = "{n.replace("_", " ").capitalize()}"', f'action_type = {t}', f'toplevel_paths = PackedStringArray("{H[0]}", "{H[1]}")', '']
sub = lambda ids: '[' + ', '.join(f'SubResource("{i}")' for i in ids) + ']'
o += ['[sub_resource type="OpenXRActionSet" id="set"]', 'resource_name = "godot"', 'localized_name = "PNU VR"', f'actions = {sub(["a_" + n for n in ACT])}', '']; P = []
for k, (path, B) in enumerate(MAP.items()):
    ids = []
    for n, L in B.items():
        for p in L: i = f'b{k}_{len(ids)}'; ids.append(i); o += [f'[sub_resource type="OpenXRIPBinding" id="{i}"]', f'action = SubResource("a_{n}")', f'binding_path = "{p}"', '']
    P.append(f'p{k}'); o += [f'[sub_resource type="OpenXRInteractionProfile" id="p{k}"]', f'interaction_profile_path = "/interaction_profiles/{path}"', f'bindings = {sub(ids)}', '']
o += ['[resource]', 'action_sets = [SubResource("set")]', f'interaction_profiles = {sub(P)}', '']
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../godot/openxr_action_map.tres'), 'w').write('\n'.join(o)); print('동작', len(ACT), '연결', sum(len(L) for B in MAP.values() for L in B.values()))
