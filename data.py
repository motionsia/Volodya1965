# -*- coding: utf-8 -*-
"""Справочники сайта.

Сами данные лежат в content/*.json и правятся руками или через редактор
(admin/index.html). Этот модуль их только подаёт сборщику — менять его
при обновлении контента не нужно.
"""

from contentdb import (BRAND, DESTINATIONS, SERVICES, SERVICE_GROUPS,
                       STAGES, TESTIMONIALS, COURSE, QUIZ)   # noqa: F401
