extends Node
## 시스템 사이의 알림 통로. UI와 게임 로직이 서로를 직접 참조하지 않도록 한다.

## 인게임 캐릭터 크기(24/32px)가 바뀌었을 때
signal sprite_size_changed(size: int)
