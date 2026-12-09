# -*- coding: utf-8 -*-
"""Build locales/en.json and locales/ko.json from the master table below."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "locales"

# Each entry: key -> (english, korean)
T: dict[str, tuple[str, str]] = {}


def add(key: str, en: str, ko: str) -> None:
    if key in T:
        raise SystemExit(f"duplicate key: {key}")
    T[key] = (en, ko)


# ---- language select (UI itself is English-first before choice) ----
add("lang.title", "Select Your Language", "언어를 선택하세요")
add("lang.subtitle", "Choose your preferred language.", "사용할 언어를 골라 주세요.")
add("lang.ko", "한국어", "한국어")
add("lang.en", "English", "English")

# ---- menu ----
add("menu.title", "HAMFIA", "햄찌 도적단")
add("menu.tagline", "PC Web · Co-op for up to 2", "PC 웹 · 최대 2인 협동")
add("menu.solo", "Go Solo", "혼자 출동하기")
add("menu.coop", "Go with a Friend", "친구와 출동하기")
add("menu.coop_hint", "Friend mode needs the local multiplayer server\n(run npm start in the server folder)", "친구와 출동은 로컬 멀티 서버가 필요해요\n(server 폴더에서 npm start)")
add("menu.settings", "Settings", "설정")

# ---- common ui ----
add("ui.back", "Back", "뒤로")
add("ui.close", "Close Esc", "닫기 Esc")
add("ui.cancel", "Cancel", "취소")
add("ui.confirm", "OK", "확인")
add("ui.locked", "Locked", "잠김")
add("ui.error", "Error", "오류")
add("ui.menu", "Menu", "메뉴로")
add("ui.retry", "Retry Enter", "다시 하기 Enter")
add("ui.retry_r", "Retry R", "다시 하기 R")
add("ui.hq", "HQ Enter", "본부로 Enter")
add("ui.settings", "Settings", "설정")
add("ui.language", "Language", "언어")
add("ui.from_scratch", "Start Over", "처음부터")
add("ui.reset_confirm", "Erase for real?", "정말 지울까요?")
add("ui.reset_warn", "Press again to wipe the save and restart with just the leader", "한 번 더 누르면 저장이 지워지고 대장 혼자 처음부터 시작해요")
add("ui.reset_done", "Starting fresh!", "처음부터 다시 시작해요")
add("ui.next_fmt", "Next: {0} N", "다음: {0} N")
add("hq.crew_need", "Need {0} hamsters", "{0}마리가 들어야 해요")
add("hq.owned_count", "{0}   {1} / {2}", "{0}   {1} / {2}개")
add("hq.dots_name", "{0}   {1}", "{0}   {1}")

# ---- HQ ----
add("hq.title_fmt", "HAMFIA HQ  |  {0} (Rank {1} · {2})", "햄찌 도적단 본부  |  {0} ({1}등급 {2})")
add("hq.tab.ops", "Ops Room", "작전실")
add("hq.tab.crew", "Recruit", "동료 영입")
add("hq.tab.shop", "Gear Shop", "장비 상점")
add("hq.tab.vault", "Vault", "금고")
add("hq.tab.codex", "Codex", "도감")
add("hq.tab.settings", "Settings", "설정")
add("hq.seeds_fmt", "Sunflower Seeds  {0}", "해바라기씨  {0}해씨")
add("hq.crew_stats_fmt", "Crew {0} · Dorm LV.{1} (max {2})", "도적단 {0}마리 · 숙소 LV.{1} (최대 {2})")
add("hq.recruit_hint", "You've got seeds! Grab your first buddy in [Recruit]", "해바라기씨가 모였어요! [동료 영입]에서 첫 동료를 데려와요")
add("hq.chapter_fmt", "Chapter {0} · {1}", "챕터 {0} · {1}")
add("hq.deploy", "Deploy", "출동")
add("hq.need_recruit", "Need recruits", "영입 필요")
add("hq.need_recruit_n", "Need {0} hamsters", "영입 필요 ({0}마리)")
add("hq.clear_prev", "Clear the previous heist to unlock", "앞 작전을 성공하면 열려요")
add("hq.clear_chapter", "Finish the previous chapter to unlock", "앞 챕터를 끝내면 열려요")
add("hq.chapter_item_fmt", "Unlocks after Chapter {0}'s {1}", "챕터 {0}의 {1} 얻으면 열려요")
add("hq.dorm_info", "Dorm LV.{0} | up to {1} hamsters (leader included)", "숙소 LV.{0} | 최대 {1}마리 (대장 포함)")
add("hq.dorm_expand_hint", "\nExpand for up to {0} hamsters", "\n확장하면 최대 {0}마리")
add("hq.expand", "Expand {0}", "확장 {0}")
add("hq.max_level", "Maxed out", "최고 단계")
add("hq.recruits_header", "Recruits (next hire {0} seeds)", "영입 후보 (다음 영입 {0}해씨)")
add("hq.join", "You're in!", "함께해요!")
add("hq.recruit_btn", "Hire {0}", "영입 {0}")
add("hq.shop_header", "Gear sticks around once you buy it", "장비는 한 번 사면 계속 효과가 있어요")
add("hq.bought", "Owned", "다 샀어요")
add("hq.buy", "Buy {0}", "구매 {0}")
add("hq.consumables", "Consumables (gone after you use them on a heist)", "소모품 (작전 중에 쓰면 없어져요)")
add("hq.vault_header", "Treasure Vault  {0} / {1}  ·  Legendaries aren't sold. Slotting one closes that place", "보물 금고  {0} / {1}  ·  전설 보물은 팔지 않아요. 금고에 넣으면 그 장소가 닫혀요")
add("hq.on_display", "On display", "전시 중")
add("hq.empty_slot", "Empty", "비어 있음")
add("hq.codex_header", "Loot Codex  {0} / {1}", "물건 도감  {0} / {1}")
add("hq.stolen_n", "Stolen {0}×", "반출 {0}번")
add("hq.not_stolen_yet", "Not stolen yet", "아직 못 훔쳤어요")
add("hq.stage_title", "{0}. {1}", "{0}. {1}")
add("hq.value_crew", "{0} seeds · {1}", "{0}해씨 · {1}")
add("hq.lang_hint", "Changes apply right away. Progress is kept.", "바로 적용돼요. 진행 상황은 그대로예요.")
add("hq.our_crew", "Our crew", "우리 도적단")
add("hq.speed_mult", "Move speed ×{0}", "이동 속도 x{0}")
add("hq.carry_mult", "Carry speed ×{0}", "운반 속도 x{0}")
add("hq.search_mult", "Search time ×{0}", "여는 시간 x{0}")
add("hq.per_level", "{0} (per level)", "{0} (단계마다)")
add("msg.bought", "Bought {0}!", "{0} 구매!")
add("msg.recruited", "Hired {0}!", "{0} 영입 완료!")
add("msg.dorm_upgraded", "Dorm expanded!", "숙소를 넓혔어요!")
add("msg.got_consumable", "Packed a {0}!", "{0} 하나 챙겼어요!")

# ---- errors ----
add("err.unknown_candidate", "Unknown recruit", "없는 후보예요")
add("err.already_recruited", "Already hired", "이미 영입했어요")
add("err.dorm_full", "Dorm is full (expand it first)", "숙소가 꽉 찼어요 (숙소 확장 필요)")
add("err.not_enough_seeds", "Not enough sunflower seeds", "해바라기씨가 부족해요")
add("err.max_level", "Already maxed", "최고 단계예요")
add("err.unknown_item", "Unknown item", "없는 물건이에요")
add("err.sold_out", "Fully upgraded", "다 샀어요")
add("err.consumable_max", "Can't carry more (max {0})", "더 들고 갈 수 없어요 (최대 {0}개)")

# ---- recruits ----
for look, en, ko in [
    ("golden", "Goldie", "골디"),
    ("white", "Fluffball", "솜뭉치"),
    ("gray", "Ashy", "잿빛이"),
    ("black", "Inky", "까망이"),
    ("cream", "Creamy", "크림이"),
    ("cocoa", "Cocoa", "코코아"),
    ("orange", "Tangerine", "귤이"),
    ("silver", "Silverbell", "은방울"),
    ("choco", "Choco", "초코"),
]:
    add(f"recruit.{look}", en, ko)

# ---- shop ----
add("shop.shoes.name", "Hamster Sneakers", "햄찌 운동화")
add("shop.shoes.desc", "Crew move speed +12%", "도적단 이동 속도 +12%")
add("shop.gloves.name", "Grip Gloves", "미끄럼 방지 장갑")
add("shop.gloves.desc", "Carry speed +15%", "물건 운반 속도 +15%")
add("shop.teeth.name", "Tough Incisors", "튼튼 앞니")
add("shop.teeth.desc", "Drawer/door open time −20%", "서랍·문 여는 시간 -20%")
add("shop.flashlight.name", "Flashlight", "손전등")
add("shop.flashlight.desc", "At heist start, the richest stash sparkles", "작전 시작 때 가장 값진 물건을 숨긴 곳이 반짝여요")
add("shop.cart.name", "Mini Cart", "미니 수레")
add("shop.cart.desc", "Counts as one hamster when you carry yourself (solo phone heists!)", "직접 운반 때 수레가 한 마리 몫을 들어요 (혼자서 휴대폰도!)")
add("shop.bundle.name", "Loot Satchel", "도둑 보따리")
add("shop.bundle.desc", "While carrying, press E to tuck one small item and haul it out together", "직접 운반 중 작은 물건 하나를 E로 더 담아 함께 반출해요")
add("shop.treat.name", "Cat Treat", "고양이 간식")
add("shop.treat.desc", "Drop with T mid-heist — the cat snacks for 6 seconds", "작전 중 T로 떨어뜨리면 고양이가 6초 동안 먹느라 멈춰요")

# ---- ranks ----
for code, en_n, ko_n, en_hq, ko_hq in [
    ("F", "Neighborhood Tiny Thief", "동네 꼬마 도둑", "Cardboard Box", "종이상자"),
    ("E", "Rookie Crew", "신생 도적단", "Little Secret Hideout", "작은 비밀 아지트"),
    ("D", "Alley Outlaws", "골목의 무법자", "Expanded Hideout", "확장된 아지트"),
    ("C", "Pro Heist Crew", "전문 도적단", "Pro Crew HQ", "전문 도적단 본부"),
    ("B", "Infamous Crew", "악명 높은 도적단", "Vast Underground HQ", "대규모 지하 본부"),
    ("A", "Top Phantom Crew", "최고의 괴도단", "Premium Secret HQ", "최고급 비밀 본부"),
    ("S", "Legendary HAMFIA", "전설의 HAMFIA", "Legendary HAMFIA HQ", "전설의 HAMFIA 본부"),
]:
    add(f"rank.{code}.name", en_n, ko_n)
    add(f"rank.{code}.hq", en_hq, ko_hq)

# ---- places / treasures ----
add("place.oneroom", "Studio Apartment", "자취생의 원룸")
add("place.house", "Human House", "인간의 집")
add("place.house_alt", "Family Home", "일반 가정집")
add("place.mart", "Big Mart", "대형 마트")
add("place.mansion", "Fancy Mansion", "부잣집 저택")
add("place.palace", "Royal Gallery", "왕실 보물관")
add("place.museum", "Museum", "박물관")
add("treasure.gold_watch", "Golden Watch", "황금 손목시계")
add("treasure.gold_tv", "Golden TV", "황금 텔레비전")
add("treasure.gold_seed", "Giant Golden Seed", "황금 해바라기씨")
add("treasure.gold_piano", "Golden Piano", "황금 피아노")
add("treasure.gold_crown", "Royal Golden Crown", "왕실의 황금 왕관")
add("treasure.gold_statue", "Golden Hamster Statue", "황금 햄스터상")
add("treasure.piggy_bank", "Golden Piggy Bank", "황금 저금통")

# ---- items ----
ITEMS = {
    "sock": ("Sock", "양말"),
    "hairpin": ("Hairpin", "머리핀"),
    "coin": ("Coin", "동전"),
    "wallet": ("Wallet", "지갑"),
    "phone": ("Phone", "휴대폰"),
    "mug": ("Mug", "머그컵"),
    "remote": ("Remote", "리모컨"),
    "snack_box": ("Snack Box", "간식 상자"),
    "small_bag": ("Small Bag", "작은 가방"),
    "ring": ("Ring", "반지"),
    "shower_puff": ("Shower Puff", "샤워볼"),
    "laptop": ("Laptop", "노트북"),
    "chair": ("Chair", "의자"),
    "gold_watch": ("Golden Watch", "황금 손목시계"),
    "piggy_bank": ("Golden Piggy Bank", "황금 저금통"),
}
for iid, (en, ko) in ITEMS.items():
    add(f"item.{iid}.name", en, ko)

# ---- stages ----
STAGES = {
    "room_s01": ("First Infiltration", "첫 잠입", "A sleepy cat is prowling. Grab the sock on the floor and sneak to the door!", "느릿느릿 고양이가 돌아다녀요. 들키지 않게 바닥의 양말을 들고 현관으로!"),
    "room_s02": ("Dodge the Cat", "고양이를 피해서", "The cat's a bit livelier. Find the hairpin without getting spotted.", "고양이가 조금 더 부지런해졌어요. 눈에 띄지 않게 머리핀을 찾아요"),
    "room_s03": ("Three Coins", "동전 세 닢", "Scoop up coins around the room. One of them is tucked away.", "방 여기저기 굴러다니는 동전을 모아요. 하나는 어딘가 숨어 있대요"),
    "room_s04": ("Wallet Job", "지갑 털기", "A wallet needs a buddy. Carry it together.", "지갑은 혼자 못 들어요. 동료와 함께 옮겨요"),
    "room_s05": ("Phone Team-up", "휴대폰 협동 운반", "The bed phone needs 2 hamsters. Send an auto-carry team with Q.", "침대 위 휴대폰은 2마리가 필요해요. Q로 자동 운반팀을 보내 봐요"),
    "room_s06": ("Mug Heist", "머그컵 대작전", "The desk mug is big and heavy. Find a wide path between the furniture.", "책상 위 머그컵은 크고 무거워요. 가구 사이 넓은 길을 찾아요"),
    "room_s07": ("Remote & Wallet", "리모컨과 지갑", "Two targets at once! One team on the remote, one on the wallet.", "두 가지를 동시에! 한 팀은 리모컨, 한 팀은 지갑"),
    "room_s08": ("Snack Box", "간식 상자", "The cat's on edge. Slip the snack box out without a chase.", "고양이가 예민해졌어요. 추격을 피해 간식 상자를 빼내요"),
    "room_s09": ("Small Bag", "작은 가방", "Time's tight. Call scattered buddies back with R after the haul.", "시간이 빠듯해요. 운반 뒤 흩어진 동료를 R로 불러 모아요"),
    "room_s10": ("Golden Watch", "황금 손목시계", "Chapter 1 finale! All five hamsters must lift it together.", "챕터 1 최종 작전! 다섯 마리 전원이 함께 들어야 해요"),
    "house_s01": ("The Bedroom", "집사의 침실", "First house job! The small bag needs three. Search the bedroom.", "인간의 집 첫 작전! 작은 가방은 세 마리가 들어야 해요. 침실 곳곳을 뒤져 봐요"),
    "house_s02": ("Living Room Sofa", "거실 소파 작전", "Phone on the TV and a snack box somewhere in the living room. Split into two teams.", "TV 위 휴대폰과 거실 어딘가의 간식 상자. 두 팀으로 나눠 움직여요"),
    "house_s03": ("Laptop Job", "노트북 대작전", "The study is open. Five hamsters must team up for the laptop.", "서재까지 열렸어요. 노트북은 다섯 마리가 힘을 합쳐야 들 수 있어요"),
    "house_s04": ("Laundry Day", "빨래하는 날", "Mug on the tub plus two shower puffs! Cat patrols bedroom and bath.", "욕조 위 머그컵과 샤워볼 두 개! 고양이가 침실과 화장실을 오가요"),
    "house_s05": ("Kitchen Raid", "부엌 털이", "A quick cat watches kitchen and living room. Pull the bag and phone together.", "빠른 고양이가 부엌과 거실을 지켜요. 가방과 휴대폰을 함께 빼내요"),
    "house_s06": ("Take the Chair", "의자째로", "The whole kitchen chair! Needs seven (expand the dorm and hire more).", "부엌 의자를 통째로! 일곱 마리가 필요해요 (숙소를 넓혀 동료를 더 모아요)"),
    "house_s07": ("Golden Piggy Bank", "황금 저금통", "Chapter 2 finale! Eight hamsters haul the golden piggy bank.", "챕터 2 최종 작전! 여덟 마리가 함께 집사의 황금 저금통을 옮겨요"),
}
for sid, (en_n, ko_n, en_d, ko_d) in STAGES.items():
    add(f"stage.{sid}.name", en_n, ko_n)
    add(f"stage.{sid}.desc", en_d, ko_d)

add("stage.place.oneroom", "Studio Apartment", "자취생의 원룸")
add("stage.place.house", "Human House", "인간의 집")

# ---- time events ----
add("event.time_60", "One minute left!", "남은 시간 1분!")
add("event.time_30_owner", "The roommate left the convenience store!", "자취생이 편의점에서 나왔어요!")
add("event.time_30_house", "The human is almost home!", "집사가 집 근처에 도착했어요!")
add("event.time_10_door", "Footsteps outside the front door…", "현관문 밖에서 발소리가 들려요…")

# Map raw Korean event strings → keys (Mission looks up via I18n.event_key)
EVENT_ALIASES = {
    "남은 시간 1분!": "event.time_60",
    "자취생이 편의점에서 나왔어요!": "event.time_30_owner",
    "집사가 집 근처에 도착했어요!": "event.time_30_house",
    "현관문 밖에서 발소리가 들려요…": "event.time_10_door",
}

# ---- mission / HUD ----
add("mission.start", "Heist start! Must-steal: {0}", "작전 시작! 필수 목표: {0}")
add("mission.required_met", "Must-steal done! Grab more loot or escape at the door", "필수 목표 달성! 더 훔치거나 출입구에서 탈출하세요")
add("mission.loot_out", "{0} secured! +{1} seeds", "{0} 반출 성공! +{1}해씨")
add("mission.bundle_out", "Satchel also dropped {0}! +{1} seeds", "보따리 속 {0}도 반출! +{1}해씨")
add("mission.need_drop_to_escape", "Carry the loot into the door zone or put it down first", "물건을 출입구 안까지 옮기거나 내려놓고 탈출하세요")
add("mission.escape_zone_only", "You can only escape on the door mat", "출입구(현관 매트)에서만 탈출할 수 있어요")
add("mission.no_path", "No path to the exit", "출입구까지 지나갈 길이 없어요")
add("mission.path_blocked_fmt", "{0}: path to the exit is blocked", "{0}: 출입구까지 길이 막혔어요")
add("mission.assign_start", "{0} carry team of {1} — go!", "{0} 운반팀 {1}마리 출발!")
add("mission.assign_title", "Assign {0} team", "{0} 운반팀 배정")
add("mission.cancel_safe", "Canceled {0}. Buddies are coming back", "{0} 운반을 취소했어요. 동료가 돌아와요")
add("mission.cancel_danger", "Canceled {0}. Buddies are hiding", "{0} 운반을 취소했어요. 동료가 숨어요")
add("mission.drop", "Put down {0}", "{0}을(를) 내려놓았어요")
add("mission.drop_flee", "Put down {0}. Buddies are hiding", "{0}을(를) 내려놓았어요. 동료가 숨어요")
add("mission.drop_short", "Not enough paws — put down {0}", "{0}을(를) 들 힘이 부족해 내려놓았어요")
add("mission.direct_carry", "Carrying {0}! Arrow keys to the door (E to drop)", "{0} 직접 운반! 방향키로 출입구까지 (E 내려놓기)")
add("mission.near_item", "Stand by an item to assign", "물건 앞에서 배정할 수 있어요")
add("mission.no_assign_direct", "Can't assign while carrying yourself", "직접 운반 중엔 배정할 수 없어요")
add("mission.no_cancel_team", "No carry team to cancel", "취소할 운반팀이 없어요")
add("mission.no_loot", "Nothing to carry here", "옮길 물건이 없어요")
add("mission.team_cap", "Only {0} auto-carry teams at once", "자동 운반팀은 동시에 {0}팀까지예요")
add("mission.assign_range", "Assign between {0}–{1} hamsters", "배정 인원은 {0}~{1}마리예요")
add("mission.followers_short", "Not enough followers (have {0} / need {1}, leader not counted)", "따라오는 동료가 부족해요 (현재 {0} / 필요 {1}마리, 대장 제외)")
add("mission.crew_short", "Not enough crew (have {0} / need {1}){2}", "인원이 부족해요 (현재 {0} / 필요 {1}마리){2}")
add("mission.cart_help", " | Mini cart covers one hamster's share", " | 미니 수레가 있으면 한 마리 몫을 해요")
add("mission.power_short", " | Not strong enough", " | 힘이 부족해요")
add("mission.called", "Called {0} buddies", "동료 {0}마리를 불렀어요")
add("mission.nobody_to_call", "Nobody waiting to call", "부를 동료가 없어요")
add("mission.cat_suspect", "The cat noticed something", "고양이가 뭔가 눈치챘어요")
add("mission.cat_chase", "The cat is chasing!", "고양이가 쫓아와요!")
add("mission.cat_caught_one", "The cat grabbed one! Scatter and hide", "고양이가 한 마리를 물고 가요! 지금 흩어져서 피해요")
add("mission.leader_caught", "Leader caught!", "대장이 붙잡혔어요")
add("mission.leader_passed", "Leader caught. A buddy takes over", "대장이 붙잡혔어요. 동료가 이어 받아요")
add("mission.all_caught", "The cat caught everyone", "고양이가 모두를 붙잡았어요")
add("mission.treat_used", "Cat treat! Busy snacking for {0}s ({1} left)", "고양이 간식! {0}초 동안 먹느라 바빠요 (남은 간식 {1})")
add("mission.no_treat", "No cat treats (buy some at HQ)", "고양이 간식이 없어요 (본부 상점에서 살 수 있어요)")
add("mission.no_cat", "No cat around right now", "지금은 고양이가 없어요")
add("mission.search_need", "Need {0} to open {1} (have {2})", "힘이 부족해요! {1} 열려면 {0}마리가 필요해요 (지금 {2}마리)")
add("mission.searching", "Opening {0}…", "{0} 여는 중…")
add("mission.found", "Found {0} in {1}!", "{1} 안에서 {0} 찾았어요!")
add("mission.empty", "{0} is empty…", "{0} 텅 비어 있어요…")
add("mission.note_read", "Oh right — {0}", "아 맞다, {0}")
add("mission.bundle_pack", "Tucked {0} in the satchel! It comes out with you", "보따리에 {0} 담았어요! 반출하면 함께 나가요")
add("mission.bundle_drop", "{0} fell out of the satchel", "보따리에서 {0} 떨어졌어요")
add("mission.required_count", "{0} ×{1}", "{0} {1}개")
add("hud.value_goal", "Loot {0} seeds | Goal {1}", "획득 {0}해씨 | 목표 {1}")
add("hud.crew_line", "Pack {0} | Carry {1} | Wait {2}", "무리 {0} | 운반 {1} | 대기 {2}")
add("hud.assign_info", "{0} seeds | Need {1} | Followers {2} (not counting leader)", "{0}해씨 | 필요 {1} | 따라오는 동료 {2}마리 (대장 제외)")
add("hud.item_seed", "{0}  {1} seeds", "{0}  {1}해씨")
add("hud.speed_eta", "Speed {0} | ETA ~{1}s", "속도 {0} | 예상 도착 약 {1}초")
add("hud.auto_line", "{0} | {1} seeds | {2} | Speed {3}–{4}\n{5} | Q assign team", "{0} | {1}해씨 | {2} | 속도 {3}~{4}\n{5} | Q 운반팀 배정")
add("hud.direct_line", "{0} | E carry ({1})", "{0} | E 직접 운반 ({1}마리)")
add("hud.direct_short", "Not enough for a self-carry ({0}/{1})", "직접 운반 인원 부족 ({0}/{1})")
add("hud.open_spot", "{0} | E peek\nNeed {1} | {2}s (have {3})", "{0} | E 열어 보기\n{1}마리 필요 | {2}초 (지금 {3}마리)")
add("hud.note_line", "{0} | E read", "{0} | E 읽기")
add("hud.search_bar", "Opening {0}… ({1})\n[{2}{3}] {4}%", "{0} 여는 중… ({1}마리)\n[{2}{3}] {4}%")
add("hud.carry_status", "Carrying {0} | {1} hamsters | Speed {2}\nArrows to the door mat | {3}", "{0} 직접 운반 중 | {1}마리 | 속도 {2}\n방향키로 출입구(현관 매트)까지 | {3}")
add("hud.exit_safe", "Door safe zone | F escape", "출입구 안전구역 | F 탈출")
add("hud.exit_fail_hint", "  (escape without must-steal = fail)", "  (필수 목표 미달성: 탈출하면 실패)")
add("hud.waiting_followers", "\n{0} buddies waiting", "\n대기 중인 동료 {0}마리")
add("hud.btn.assign", "Assign Q", "배정 Q")
add("hud.btn.assign_enter", "Assign Enter", "배정 Enter")
add("hud.btn.drop", "Drop E", "내려놓기 E")
add("hud.btn.action", "Action E", "행동 E")
add("hud.btn.call", "Call R", "호출 R")
add("hud.btn.escape", "Escape F", "탈출 F")
add("hud.btn.treat", "Treat T ({0})", "간식 T ({0})")
add("hud.btn.treat0", "Treat T", "간식 T")
add("hud.btn.bundle", "E stash {0}", "E {0} 보따리에 담기")
add("hud.must", "Must", "필수")
add("hud.bonus", "Bonus", "추가")
add("hud.auto", "Auto", "자동")
add("hud.direct", "Self", "직접")
add("hud.carrying_pct", "Carrying {0}%", "운반 중 {0}%")
add("hud.gathering", "Gathering", "모이는 중")
add("hud.arrived", "At the door", "출입구 도착")
add("hud.dropped", "Dropped", "내려놓음")
add("hud.escape_prompt", "Press F or [Escape] to leave", "탈출하려면 F 또는 [탈출]")
add("hud.carriers_one", "{0} hamster", "{0}마리")
add("hud.carriers_range", "{0}–{1} hamsters", "{0}~{1}마리")
add("result.success", "Heist success!", "작전 성공!")
add("result.fail", "Heist failed…", "작전 실패…")
add("result.sale_line", "Sale {0} seeds", "판매 수익 {0}해씨")
add("result.total_fmt", "+{0} seeds  (owned {1})", "+{0}해씨  (보유 {1})")
add("result.safe_escape", "Everyone escaped", "전원 탈출")
add("result.seeds_goal", "{0} seeds", "{0}해씨")
add("result.rank_up", "Rank up! {0} 「{1}」 — HQ becomes {2}", "도적단 승급! {0}등급 「{1}」 — 본부가 {2}(으)로 바뀌어요")
add("result.codex_new", "New in codex: {0}", "도감에 새로 등록: {0}")
add("settle.sale", "Sale", "판매 수익")
add("settle.first_clear", "First-clear bonus", "최초 클리어 보상")
add("settle.bonus", "Bonus-goal reward", "추가 목표 보상")
add("settle.perfect", "Clean-escape reward", "전원 탈출 보상")
add("settle.legendary_first", "First legendary: {0}", "전설 보물 최초 획득: {0}")
add("settle.legendary_repeat", "{0} repeat haul", "{0} 반복 획득")
add("fail.timeout", "Time's up — must-steal not out", "제한시간 안에 필수 목표를 반출하지 못했어요")
add("fail.timeout_ok", "Time's up (must-steal was done)", "시간 종료 (필수 목표는 달성)")
add("fail.escape_no_goal", "Escaped without the must-steal", "필수 목표 없이 탈출했어요")
add("fail.escape_ok", "Escaped!", "탈출 성공")

# ---- tutorial ----
add("tutorial.prefix", "Tutorial  ", "튜토리얼  ")
add("tutorial.s1.title", "1. Move", "1. 움직이기")
add("tutorial.s1.text", "Move the leader with the arrow keys (WASD).", "방향키(WASD)로 대장을 움직여요.")
add("tutorial.s2.title", "2. Pick an item", "2. 물건 고르기")
add("tutorial.s2.text", "Walk to the sock the arrow points at.", "화살표가 가리키는 양말 앞까지 가요.")
add("tutorial.s3.title", "3. Self-carry", "3. 직접 운반")
add("tutorial.s3.text", "Press E to pick up the sock. It's light enough for one hamster.", "E를 눌러 양말을 들어요. 혼자서도 들 수 있는 가벼운 물건이에요.")
add("tutorial.s4.title", "4. Secure it", "4. 반출")
add("tutorial.s4.text", "Carry it onto the green door mat to secure it. Stay out of the cat's front view!", "초록색 출입구(현관 매트)까지 옮기면 반출돼요. 고양이 앞쪽 시야는 피해서!")
add("tutorial.s5.title", "5. Escape", "5. 탈출")
add("tutorial.s5.text", "Must-steal done! Press F on the mat to escape.\nWant more loot? Read the fridge note with E.", "필수 목표 달성! 출입구 안에서 F를 누르면 탈출해요.\n더 훔치려면 냉장고 쪽지를 E로 읽어 숨긴 물건을 찾아봐요.")
add("tutorial.cat_warn", "Cat's onto you! Duck behind furniture or under the bed", "고양이가 눈치챘어요! 가구 뒤나 침대 밑으로 피하면 놓쳐요")

# ---- multiplayer ----
add("lobby.title", "Go with a Friend", "친구와 출동하기")
add("lobby.blurb", "Just a nickname — no signup · max 2 players", "회원가입 없이 닉네임만으로 입장 · 최대 2명")
add("lobby.nick", "Nickname", "닉네임")
add("lobby.nick_default", "Hammy", "햄찌")
add("lobby.server", "Server URL", "서버 주소")
add("lobby.create", "Create Room", "방 만들기")
add("lobby.join", "Join Code", "코드 입장")
add("lobby.code_ph", "Invite code", "초대 코드")
add("lobby.code_none", "Invite code: —", "초대 코드: —")
add("lobby.code_fmt", "Invite code: {0}", "초대 코드: {0}")
add("lobby.link_none", "Invite link: —", "초대 링크: —")
add("lobby.link_fmt", "Invite link: {0}", "초대 링크: {0}")
add("lobby.waiting", "Waiting…", "대기 중…")
add("lobby.ready", "Ready", "준비")
add("lobby.unready", "Cancel Ready", "준비 취소")
add("lobby.connecting", "Connecting…", "서버 연결 중…")
add("lobby.connect_fail", "Couldn't connect. Did you run npm start in server/?", "연결 실패. server에서 npm start 했는지 확인하세요.")
add("lobby.connected", "Connected", "서버 연결됨")
add("lobby.disconnected", "Disconnected from server", "서버 연결이 끊겼어요")
add("lobby.server_fail", "Can't reach server ({0})", "서버에 연결할 수 없어요 ({0})")
add("lobby.need_code", "Enter an invite code", "초대 코드를 입력하세요")
add("lobby.roster", "Lobby {0}/2\n{1}", "대기실 {0}/2\n{1}")
add("lobby.me_suffix", " (you)", " (나)")
add("lobby.wait_friend", "Wait for your friend or press Ready", "친구를 기다리거나 준비를 눌러 주세요")
add("lobby.wait_both", "Starting when both are ready", "둘 다 준비하면 시작해요")
add("lobby.starting", "Starting soon…", "곧 시작해요…")
add("mp.hud", "Co-op heist | Esc to leave", "친구와 출동 중 | Esc 나가기")
add("mp.room_line", "Room {0} | You: {1} | Players {2} | Esc leave", "방 {0} | 나: {1} | 인원 {2} | Esc 나가기")
add("mp.left", "{0} left", "{0} 님이 나갔어요")
add("mp.lost", "Lost connection to the server", "서버와 연결이 끊겼어요")

# ---- spot name fallbacks (common props) ----
SPOTS = {
    "r_dresser": ("Pink Dresser", "분홍 서랍장"),
    "r_ns": ("Alarm Nightstand", "알람시계 협탁"),
    "r_wardrobe": ("Wardrobe", "옷장"),
    "r_laundry": ("Laundry Basket", "빨래 바구니"),
    "r_desk": ("Desk Drawer", "책상 서랍"),
    "r_boxes": ("Moving Boxes", "이사 상자"),
    "b_vanity": ("Sink Cabinet", "세면대 수납장"),
    "k_counter": ("Sink Drawer", "싱크대 서랍"),
    "k_shoecab": ("Shoe Cabinet", "신발장"),
}
for sid, (en, ko) in SPOTS.items():
    add(f"spot.{sid}.name", en, ko)

add("note.somewhere", "somewhere…", "어디 뒀더라…")
add("note.inside_furniture", "inside the furniture", "가구 위")
add("note.in_closet", "in the wardrobe", "옷장 안")
add("note.on_tv", "on the TV stand", "TV장 위")
add("note.surface_front", "top + front", "윗면 + 앞면")


def write() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    en = {k: v[0] for k, v in sorted(T.items())}
    ko = {k: v[1] for k, v in sorted(T.items())}
    (OUT / "en.json").write_text(json.dumps(en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "ko.json").write_text(json.dumps(ko, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    aliases = {k: v for k, v in EVENT_ALIASES.items()}
    (OUT / "event_aliases.json").write_text(json.dumps(aliases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(en)} keys → locales/en.json, locales/ko.json")


if __name__ == "__main__":
    write()
