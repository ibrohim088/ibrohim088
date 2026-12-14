План: деплой сайтов через git push (Netlify + GitHub)

Сейчас сайты выкладываются вручную: файлы перетаскиваю в Netlify (drag & drop).
Цель: делаю git push в ветку site, и Netlify сам обновляет нужный сайт.
Домены и DNS не трогаем, кроме новых поддоменов.
Порядок этапов взят из upcoming.txt (обновлено 15.12.2026).

ЧТО ЕСТЬ СЕЙЧАС (проверено 14.12.2026)

1. zibrohim.uz - работает, Netlify, загружен вручную.
2. wiki.zibrohim.uz - не открывается, в DNS нет записи. Надо проверить.
3. hackathon.zibrohim.uz - показывает Boramizmi AI (Netlify-сайт hackathon-lumora,
    связан с отдельным репозиторием https://github.com/ibrohim088/hackathon).
4. hlumora.zibrohim.uz - пока не существует.
5. DNS домена zibrohim.uz находится у регистратора ahost.uz, не в Netlify.
    Каждый новый поддомен = CNAME-запись руками в панели ahost.
6. site/hackathon/lumora/ - папка создана, но пустая (кода пока нет).

РЕШЕНИЕ

Один репозиторий ibrohim088, ветка site.
Каждый домен = отдельный Netlify-сайт, привязанный к этому репозиторию,
но смотрит в свою папку (Base directory).
В каждой папке свой netlify.toml с правилом ignore, чтобы изменения в одной папке
не передеплоивали другие сайты.
Существующие сайты в Netlify не пересоздаём, а только привязываем к репозиторию.

БЕЗОПАСНЫЙ ПОРЯДОК (для каждого сайта, всегда именно так)

    1) Файлы + netlify.toml -> commit -> git push в ветку site.
    2) Netlify: привязать репозиторий (ветка site, Base directory),
       дождаться успешного деплоя, проверить сайт на <сайт>.netlify.app.
    3) Только потом DNS: добавить домен в Netlify, CNAME в ahost,
       дождаться HTTPS-сертификата.
    Если сделать наоборот, домен будет показывать пустой сайт, 404
    или старую версию.

СТРУКТУРА ПАПОК
site/
    idea/
    wiki/                       https://wiki.zibrohim.uz
        netlify.toml
        frontend/drafts/        черновики, не публикуются
        frontend/public/        то, что на сайте (index.html в корне)
    landing/                    https://zibrohim.uz
        (так же, как wiki)
    hackathon/                  https://hackathon.zibrohim.uz - список всех хакатонов
        netlify.toml
        public/index.html
        lumora/                 https://hlumora.zibrohim.uz (Boramizmi AI)
            netlify.toml
            .gitignore          node_modules/, dist/, .env
            package.json, package-lock.json, index.html, src/, public/ ...
            docs/               кейс, презентация, картинки - не публикуются
        <исполнитель>/          https://h<исполнитель>.zibrohim.uz (так же, как lumora)

ЭТАПЫ

1. wiki -> wiki.zibrohim.uz (СЕЙЧАС)
    Файлы:
    - Проверить, что актуальная версия сайта лежит в site/wiki/frontend/public/
      (index.html в корне этой папки). Если актуальная версия есть только
      в Netlify - скачать (Deploys -> Download) и положить туда.
    - Добавить site/wiki/netlify.toml (шаблон ниже), commit, git push в site.
    Netlify:
    - Если сайта для wiki ещё нет: Add new site -> Import an existing project.
      Если есть: Site configuration -> Build & deploy -> Link repository.
    - Репозиторий ibrohim088, ветка site, Base directory site/wiki.
      Build command и Publish directory в интерфейсе оставить пустыми -
      они берутся из netlify.toml.
    - Выключить Deploy Previews и Branch deploys
      (Branches and deploy contexts: только production-ветка site).
    - Открыть <wiki-сайт>.netlify.app и проверить, что всё на месте.
    DNS:
    - Netlify: Domain management -> Add domain -> wiki.zibrohim.uz.
    - ahost: CNAME wiki -> <wiki-сайт>.netlify.app.
    - Дождаться DNS, в Netlify проверить HTTPS (сертификат Let's Encrypt).
    Готово, когда: https://wiki.zibrohim.uz открывается по HTTPS,
    а push только в другие папки не запускает деплой wiki.

2. Перенос Boramizmi AI в site/hackathon/lumora/ (СЕЙЧАС)
    Код пока в https://github.com/ibrohim088/hackathon.
    Netlify и DNS на этом этапе НЕ трогаем - сайт продолжает работать со старого репозитория.
    - Скачать старый репозиторий во временную папку ВНЕ ibrohim088
      (git clone или Code -> Download ZIP). Делаю сам вручную: правила Claude
      в этом репозитории запрещают скачивать репозиторий целиком.
    - Скопировать в site/hackathon/lumora/ всё, КРОМЕ:
      .git/, node_modules/, dist/, .env и .env.* (секреты не коммитить).
    - Добавить site/hackathon/lumora/.gitignore (шаблон ниже).
    - Проверить, что package-lock.json есть. Если нет - npm install и закоммитить его.
    - Проверить сборку локально (Node 22):
          npm ci
          npm run build        -> должна появиться папка dist/
          npm run preview      -> открыть главную и старые пути
                                  (/checker, /destination/..., /admin)
    - Проверить, есть ли в старом репозитории public/_redirects или свой netlify.toml.
      Если есть - перенести правила в новый netlify.toml, не дублировать.
    - Записать, какие переменные окружения нужны (.env.example или
      Netlify -> hackathon-lumora -> Environment variables). При перепривязке
      репозитория они остаются в Netlify, но проверить.
    - Добавить site/hackathon/lumora/netlify.toml (шаблон ниже), commit, git push в site.
    Готово, когда: локальная сборка проходит, в git нет node_modules/, dist/, .env.

3. hlumora.zibrohim.uz -> site/hackathon/lumora/ (СЕЙЧАС, после этапа 2)
    Netlify (существующий сайт hackathon-lumora, новый НЕ создавать):
    - Site configuration -> Build & deploy -> Link repository ->
      ibrohim088, ветка site, Base directory site/hackathon/lumora.
    - Выключить Deploy Previews и Branch deploys.
    - Дождаться деплоя, проверить hackathon-lumora.netlify.app и
      hackathon.zibrohim.uz - должно работать как раньше, включая старые пути.
    DNS:
    - Netlify: Domain management -> Add domain alias -> hlumora.zibrohim.uz.
    - ahost: CNAME hlumora -> hackathon-lumora.netlify.app.
    - Дождаться DNS и HTTPS-сертификата для hlumora.
    - Только после этого сделать hlumora.zibrohim.uz основным (primary).
      Тогда hackathon.zibrohim.uz будет перенаправлять на hlumora (до этапа 5).
    После проверки:
    - Старый репозиторий hackathon архивировать (Settings -> Archive), не удалять.
    Готово, когда: https://hlumora.zibrohim.uz открывается по HTTPS и деплоится
    из ветки site.

4. landing -> zibrohim.uz (СЛЕДУЮЩИЙ ЭТАП)
    - Как этап 1, только Base directory site/landing.
    - Сначала обязательно скачать текущую версию из Netlify (Deploys -> Download)
      в site/landing/frontend/public/ - первый деплой из git заменит ручную загрузку.
    - Привязать существующий сайт zibrohim.uz к репозиторию (не пересоздавать).
    - DNS не трогаем: домен уже на этом Netlify-сайте.

5. hackathon.zibrohim.uz - страница со списком всех хакатонов (СЛЕДУЮЩИЙ ЭТАП)
    - Простая страница site/hackathon/public/index.html со ссылками на h<исполнитель>.
    - site/hackathon/netlify.toml (шаблон ниже): ignore смотрит только на
      netlify.toml и public/, поэтому изменения в lumora/ его не пересобирают.
    - push -> новый Netlify-сайт, Base directory site/hackathon -> проверить .netlify.app.
    - Убрать hackathon.zibrohim.uz с сайта hackathon-lumora, добавить на новый
      (сразу друг за другом, чтобы домен не был долго без сайта).
    - ahost: поменять CNAME hackathon на <новый сайт>.netlify.app.
    - Старые ссылки (/checker, /destination/..., /admin) перенаправить на hlumora
      (редиректы в шаблоне ниже).

ШАБЛОНЫ netlify.toml

Пути publish и ignore считаются от Base directory.
ignore: код выхода 0 = сборку пропустить, любой другой = собирать.
Проверка "$CACHED_COMMIT_REF" != "$COMMIT_REF" нужна, чтобы первый деплой
(когда кэша ещё нет) не был пропущен.

site/wiki/netlify.toml и site/landing/netlify.toml (статичный сайт, одинаковые):

```toml
# Base directory в Netlify: site/wiki (или site/landing)
[build]
  # Команды сборки нет: публикуем готовые файлы.
  publish = "frontend/public"
  # Собирать только при изменениях в netlify.toml или frontend/public
  # (правки в frontend/drafts и в других папках деплой не запускают).
  ignore = '[ "$CACHED_COMMIT_REF" != "$COMMIT_REF" ] && git diff --quiet "$CACHED_COMMIT_REF" "$COMMIT_REF" -- netlify.toml frontend/public'
```

site/hackathon/lumora/netlify.toml (Vue 3 + Vite):

```toml
# Base directory в Netlify: site/hackathon/lumora
[build]
  command = "npm run build"
  publish = "dist"
  # Собирать только при изменениях внутри site/hackathon/lumora.
  ignore = '[ "$CACHED_COMMIT_REF" != "$COMMIT_REF" ] && git diff --quiet "$CACHED_COMMIT_REF" "$COMMIT_REF" -- .'

[build.environment]
  NODE_VERSION = "22"

# Vue Router в режиме history: любой путь отдаёт index.html.
# Не нужно, если в приложении hash-режим или уже есть public/_redirects.
[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

site/hackathon/lumora/.gitignore:

```
node_modules/
dist/
.env
.env.*
!.env.example
```

site/hackathon/netlify.toml (страница списка, этап 5):

```toml
# Base directory в Netlify: site/hackathon
[build]
  publish = "public"
  # Только netlify.toml и public/ - папки хакатонов (lumora/ и др.) не в счёт.
  ignore = '[ "$CACHED_COMMIT_REF" != "$COMMIT_REF" ] && git diff --quiet "$CACHED_COMMIT_REF" "$COMMIT_REF" -- netlify.toml public'

# Старые ссылки Boramizmi AI -> hlumora
[[redirects]]
  from = "/checker"
  to = "https://hlumora.zibrohim.uz/checker"
  status = 301

[[redirects]]
  from = "/destination/*"
  to = "https://hlumora.zibrohim.uz/destination/:splat"
  status = 301

[[redirects]]
  from = "/admin"
  to = "https://hlumora.zibrohim.uz/admin"
  status = 301
```

НОВЫЙ ХАКАТОН (каждый раз одно и то же, в безопасном порядке)
    1. Папка site/hackathon/<исполнитель>/ + netlify.toml (копия шаблона lumora)
       + .gitignore, проверить сборку локально, commit, git push.
    2. Новый Netlify-сайт: ветка site, Base directory site/hackathon/<исполнитель>,
       выключить Deploy Previews и Branch deploys, проверить .netlify.app.
    3. Netlify: добавить домен h<исполнитель>.zibrohim.uz,
       ahost: CNAME h<исполнитель> -> <сайт>.netlify.app, дождаться HTTPS.
    4. Добавить ссылку на странице hackathon.zibrohim.uz.
    5. После хакатона в Netlify нажать Stop builds: сайт остаётся онлайн, деплои не тратятся.

ВАЖНО
    - После перехода на git push больше не загружать файлы вручную,
      иначе следующий push перезапишет ручную загрузку.
    - netlify.toml важнее настроек в интерфейсе Netlify. В интерфейсе
      указывать только ветку и Base directory.
    - Проверить тариф Netlify: на новом бесплатном тарифе ~300 кредитов в месяц,
      и каждый production-деплой их тратит. Поэтому пушить пачкой,
      а Deploy Previews и Branch deploys держать выключенными.
    - Секреты (.env, ключи API) не коммитить - только Netlify -> Environment variables.
    - Ветку main не мерджить в site.
