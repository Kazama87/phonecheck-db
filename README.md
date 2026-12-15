# PhoneCheck signature database

Публичная база сигнатур для приложения **PhoneCheck** (`com.phonecheck.app`).

- `signatures.json` — база в формате PhoneCheck schema v1.
- GitHub Action `.github/workflows/update-db.yml` запускается ежедневно (и вручную через Actions → Update signature database), забирает SHA-256 индикаторы из открытого фида [TweetFeed](https://github.com/0xDanielLopez/TweetFeed) (лицензия CC0-1.0), накапливает их в базе (до 5000 хешей) и коммитит обновлённый `signatures.json`.
- Ссылка для приложения (значение по умолчанию в PhoneCheck):
  `https://raw.githubusercontent.com/Kazama87/phonecheck-db/main/signatures.json`

## Формат

```json
{
  "version": 1,
  "updated": "2026-12-15",
  "hashes": [
    {"sha256": "64 hex", "name": "TweetFeed IOC", "severity": "malicious", "reason": "..."}
  ],
  "packages": [],
  "certificates": []
}
```

## Ограничения

- Хеш-база ловит только известные файлы с совпавшим SHA-256; неизвестные/перепакованные образцы не обнаруживаются.
- Фид TweetFeed — публичные IOC из соцсетей, возможны ложные срабатывания; приложение показывает причину и уровень, ничего не удаляет автоматически.
- `packages` и `certificates` можно дополнять вручную.
