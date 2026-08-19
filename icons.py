# -*- coding: utf-8 -*-
"""Тонкие линейные иконки услуг. Сетка 24×24, обводка задаётся в CSS."""

_P = {
 'full-admission-support':
   '<path d="M4 5h11l5 5v9a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z"/><path d="M15 5v5h5"/>'
   '<path d="M8 14l2.5 2.5L16 11"/>',
 'university-selection':
   '<path d="M3 9l9-4 9 4-9 4z"/><path d="M7 11v5c0 1.7 2.2 3 5 3s5-1.3 5-3v-5"/>'
   '<path d="M21 9v5"/>',
 'school-selection':
   '<path d="M4 10l8-5 8 5"/><path d="M6 10v10h12V10"/><path d="M10 20v-6h4v6"/>',
 'clearing':
   '<path d="M20 6v6a8 8 0 1 1-3-6.2"/><path d="M20 4v4h-4"/>',
 'personal-statement':
   '<path d="M5 4h9l5 5v11H5z"/><path d="M14 4v5h5"/><path d="M8 12h8"/><path d="M8 16h5"/>',
 'recommendation-letters':
   '<path d="M3 6h18v12H3z"/><path d="M3 7l9 6 9-6"/>',
 'ielts':
   '<path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z"/><path d="M3 12h18"/>'
   '<path d="M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>',
 'academic-tutoring':
   '<path d="M4 5h6a3 3 0 0 1 3 3v11a2.5 2.5 0 0 0-2.5-2H4z"/>'
   '<path d="M20 5h-6a3 3 0 0 0-3 3v11a2.5 2.5 0 0 1 2.5-2H20z"/>',
 'interview-preparation':
   '<path d="M4 5h16v11H9l-5 4z"/><path d="M9 10h6"/>',
 'visa-relocation':
   '<path d="M12 21s7-6.3 7-11a7 7 0 1 0-14 0c0 4.7 7 11 7 11z"/>'
   '<circle cx="12" cy="10" r="2.6"/>',
 'accommodation':
   '<path d="M4 11l8-6 8 6"/><path d="M6 11v9h12v-9"/><path d="M10 20v-5h4v5"/>'
   '<path d="M16 6V4h2v3.5"/>',
 'career':
   '<path d="M3 8h18v12H3z"/><path d="M9 8V6a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/>'
   '<path d="M3 13h18"/>',
 'cv':
   '<path d="M5 3h9l5 5v13H5z"/><path d="M14 3v5h5"/><circle cx="12" cy="13" r="2.2"/>'
   '<path d="M8.5 18.5c.6-1.8 1.9-2.7 3.5-2.7s2.9.9 3.5 2.7"/>',
 'linkedin':
   '<path d="M4 4h16v16H4z"/><path d="M8 10v7"/><circle cx="8" cy="7.4" r="1"/>'
   '<path d="M12 17v-4a2.6 2.6 0 0 1 5 0v4"/>',
 'job-bank':
   '<path d="M4 7h16v13H4z"/><path d="M9 7V5h6v2"/><path d="M4 12h16"/><path d="M11 12v2h2v-2"/>',
 'question-bank':
   '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.3 2.4c-.6.2-.9.7-.9 1.3v.5"/>'
   '<path d="M12 17h.01"/>',
 'education-tours':
   '<path d="M3 18h18"/><path d="M6 18V9l6-4 6 4v9"/><path d="M10 18v-4h4v4"/>'
   '<path d="M12 5V3"/>',
 'consultations':
   '<circle cx="9" cy="8.5" r="3"/><path d="M3.5 19c.7-3.2 2.9-5 5.5-5s4.8 1.8 5.5 5"/>'
   '<path d="M16 6.2a3 3 0 0 1 0 4.6"/><path d="M18.4 4a6 6 0 0 1 0 9"/>',
}

_DEFAULT = '<circle cx="12" cy="12" r="8.5"/><path d="M12 8v8"/><path d="M8 12h8"/>'


def icon(slug):
    return ('<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">%s</svg>'
            % _P.get(slug, _DEFAULT))
