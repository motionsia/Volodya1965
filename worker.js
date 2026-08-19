/**
 * Точка входа сайта на Cloudflare.
 *
 * Почти всё — обычные страницы: их отдаёт Cloudflare напрямую, быстро
 * и без участия этого кода. Сюда попадает только адрес /api/lead —
 * приём заявок с формы «Бесплатная консультация».
 *
 * Сама обработка заявки живёт в functions/api/lead.js, чтобы один и тот же
 * код работал и здесь, и на Cloudflare Pages.
 */

import { onRequestPost, onRequestGet } from './functions/api/lead.js';

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (url.pathname === '/api/lead') {
      if (request.method === 'POST') return onRequestPost({ request, env, ctx });
      if (request.method === 'GET') return onRequestGet();
      return new Response(JSON.stringify({ ok: false, error: 'method' }), {
        status: 405,
        headers: { 'Content-Type': 'application/json; charset=utf-8', Allow: 'POST' },
      });
    }

    // всё остальное — страницы сайта
    return env.ASSETS.fetch(request);
  },
};
