import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk
from copy import deepcopy
from html import escape
import csv
import re
import random
from datetime import datetime
from capture_streaming import CaptureSession
from capture_window import CaptureWindow
from embedded_video import EmbeddedVideoPanel
from dvw_format import read_dvw, write_dvw
from vsm_format import read_vsm, read_vsm_rosters
import tkinter as tk
import os
import sys

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

TRANSLATIONS = {
    "RU": {
        "app_title": "VolleyStats • Scoutboard",
        "menu_title": "VolleyStats • Scoutboard",
        "menu_sub": "Аналитический скаутинг волейбольных матчей",
        "btn_new_match": "Создать новый матч",
        "btn_demo": "Демо-матч (в реальном времени)",
        "btn_test_summary": "Тестовая игра (просмотр итогов)",
        "btn_import": "Импорт матча (.dvw / .vsm)",
        "btn_export": "Экспорт матча (.dvw)",
        "btn_back_menu": "В главное меню",
        "tab_menu": "Главное меню",
        "tab_rosters": "Настройка команд и игроков",
        "rosters_title": "Команда А (состав / ПЯ)",
        "roster_panel_title": "Ростеры",
        "lbl_team1": "Команда 1",
        "lbl_team2": "Команда 2",
        "lbl_num": "Номер",
        "lbl_name": "Имя игрока",
        "lbl_pos": "Амплуа",
        "btn_add_player": "Добавить игрока",
        "btn_team_database": "Импортировать ростер (.dvw / .vsm)",
        "team_db_title": "Импорт ростера из файла матча",
        "team_db_import": "Загрузить состав в текущую команду",
        "team_db_hint": "Откройте файл DataVolley или VolleyStation и выберите команду для текущей стороны.",
        "btn_edit_player": "Изменить",
        "btn_delete_player": "Удалить",
        "btn_start_from_roster": "Начать матч",
        "btn_select_starters": "Выбрать стартовую шестёрку",
        "edit_title": "Редактировать игрока",
        "edit_header": "Редактирование игрока",
        "btn_save": "Сохранить",
        "err_empty_name": "Имя игрока не может быть пустым!",
        "err_num_int": "Номер игрока должен быть числом!",
        "starters_title": "Стартовый состав (по 6 игроков)",
        "starters_header": "Кликните по кружку и выберите игрока из списка",
        "setter_start_zone": "Стартовая зона связующего (S):",
        "btn_next_team": "Далее →",
        "btn_confirm_starters": "Подтвердить и начать матч →",
        "err_starters_count": "В стартовом составе каждой команды должно быть ровно 6 игроков!\n(Команда 1: {c1}, Команда 2: {c2})",
        "codes_title": "Хронология матча",
        "cheatsheet_title": "Шпаргалка команд",
        "cheatsheet_text": (
            "H9A#(G64R=) — очко #9 (ош. приёма #64)\n"
            "H9A=(G64B#) — блок #64, очко\n"
            "5A# / 5A= / 5A — атака\n"
            "4B# / 4B= — блок, очко / ошибка\n"
            "2S# / 2S= — эйс / ошибка подачи\n"
            "A=/B=/S=/R= — ошибка даёт очко сопернику\n"
            "7R# / 7R+ / 7R= — приём (R# топ)\n"
            "1P# / 1P= — качественный / плохой пас\n"
            "H12C15 — замена в домашней команде\n"
            "G12C15 — замена в гостевой команде\n"
            "При одинаковых номерах используйте H или G; 1:/2: тоже поддерживаются"
        ),
        "input_hint": "Код (напр. H9A#; H/G различают домашнюю и гостевую команды)",
        "err_ambiguous_player": "Игрок не найден или номер неоднозначен. Используйте H для хозяев или G для гостей.",
        "btn_pts": "Pts",
        "btn_match_summary": "Итог матча",
        "btn_new_match_short": "Новый матч",
        "court_status_default": "Нажмите на игрока, чтобы записать действие",
        "court_status_selected": "#{num} {name} — выберите действие внизу",
        "court_err_diff_team": "Нельзя менять игроков разных команд!",
        "court_err_wrong_side": "Игрок принадлежит другой команде!",
        "btn_rotate1": "Ротация 1",
        "btn_undo": "Отменить последнее",
        "btn_log_action": "Выбрать действие",
        "btn_manual_action": "Ручной ввод",
        "manual_pick_player": "Выберите команду и игрока вручную",
        "manual_status": "Ручной ввод: игрок → действие → результат",
        "manual_select_error": "Сначала выберите команду и игрока.",
        "btn_close": "Закрыть",
        "action_picker_title": "Записать действие",
        "action_picker_prompt": "Что сделал этот игрок?",
        "panel_action_title": "Запись действия",
        "panel_team": "Команда",
        "panel_player": "Игрок",
        "panel_action": "Действие",
        "panel_result": "Результат",
        "btn_record_action": "Записать действие",
        "err_duplicate_number": "В одной команде нельзя повторять номер игрока!",
        "err_same_team_names": "Названия команд должны различаться.",
        "err_starter_duplicate": "В стартовой шестёрке нельзя повторять игрока.",
        "live_stats_title": "Статистика и рейтинг",
        "col_team": "Ком.",
        "col_num": "№",
        "col_name": "Игрок",
        "col_pos": "Поз",
        "col_att": "Ат.",
        "col_att_k": "Гол",
        "col_blk": "Бл.",
        "col_blk_k": "Стоп",
        "col_srv": "Под.",
        "col_srv_ace": "Эйс",
        "col_rtg": "Рейт.",
        "summary_tab": "Итог матча",
        "summary_title": "Итог матча: {t1} vs {t2} ({s1}:{s2})",
        "mvp_banner": "ЛУЧШИЙ ИГРОК МАТЧА (MVP)",
        "btn_download_report": "Скачать ИТОГ матча",
        "field_summary_title": "Расстановка на площадке",
        "sum_col_num": "№",
        "sum_col_name": "Имя",
        "sum_col_pts": "Очки",
        "sum_col_rtg": "Рейтинг",
        "sum_col_eff": "Эфф. %",
        "demo_log": "Демо-матч запущен. Счёт 0:0.",
        "test_log": "Сгенерирован тестовый матч",
        "set_finished": "СЕТ {s} ЗАВЕРШЁН ({a}:{b})",
        "def_t1": "Команда А",
        "def_t2": "Команда Б",
        "def_p1": ["Связующий 1", "Доигровщик 2", "Диагональный 3", "Блокирующий 4", "Блокирующий 6", "Либеро 7", "Доигровщик 9"],
        "def_p2": ["Блокирующий Г1", "Доигровщик Г3", "Блокирующий Г5", "Доигровщик Г6", "Либеро Г7", "Диагональный Г9", "Связующий Г10"],
    },
    "EN": {
        "app_title": "VolleyStats • Scoutboard",
        "menu_title": "VolleyStats • Scoutboard",
        "menu_sub": "Volleyball Match Scouting & Analytics",
        "btn_new_match": "Create New Match",
        "btn_demo": "Demo Match (Live)",
        "btn_test_summary": "Test Game (View Summary)",
        "btn_import": "Import Match (.dvw / .vsm)",
        "btn_export": "Export Match (.dvw)",
        "btn_back_menu": "Back to Main Menu",
        "tab_menu": "Main Menu",
        "tab_rosters": "Team & Player Setup",
        "rosters_title": "Team A (Roster / Lineup)",
        "roster_panel_title": "Rosters",
        "lbl_team1": "Team 1",
        "lbl_team2": "Team 2",
        "lbl_num": "Number",
        "lbl_name": "Player Name",
        "lbl_pos": "Position",
        "btn_add_player": "Add Player",
        "btn_team_database": "Import roster (.dvw / .vsm)",
        "team_db_title": "Import roster from match file",
        "team_db_import": "Load roster into current team",
        "team_db_hint": "Open a DataVolley or VolleyStation file and choose a team for the current side.",
        "btn_edit_player": "Edit",
        "btn_delete_player": "Delete",
        "btn_start_from_roster": "Start Match",
        "btn_select_starters": "Select Starting Six",
        "edit_title": "Edit Player",
        "edit_header": "Edit Player Details",
        "btn_save": "Save",
        "err_empty_name": "Player name cannot be empty!",
        "err_num_int": "Jersey number must be a number!",
        "starters_title": "Starting Lineups (6 players each)",
        "starters_header": "Click a circle and pick a player from the list",
        "setter_start_zone": "Setter starting zone (S):",
        "btn_next_team": "Next →",
        "btn_confirm_starters": "Confirm & Start Match →",
        "err_starters_count": "Each team must have exactly 6 starting players!\n(Team 1: {c1}, Team 2: {c2})",
        "codes_title": "Match timeline",
        "cheatsheet_title": "Command Cheat Sheet",
        "cheatsheet_text": (
            "H9A#(G64R=) — #9 pt (rec err #64)\n"
            "H9A=(G64B#) — #64 block point\n"
            "5A# / 5A= / 5A — attack\n"
            "4B# / 4B= — block kill / error\n"
            "2S# / 2S= — serve ace / error\n"
            "A=/B=/S=/R= — error awards opponent a point\n"
            "7R# / 7R+ / 7R= — reception (R# best)\n"
            "1P# / 1P= — good / bad set pass\n"
            "H12C15 — sub in home team\n"
            "G12C15 — sub in guest team\n"
            "Use H/G when jersey numbers repeat; 1:/2: also work"
        ),
        "input_hint": "Code (e.g. H9A#; H/G select home/guest team)",
        "err_ambiguous_player": "Player not found or jersey number is ambiguous. Use H for home or G for guest.",
        "btn_pts": "Pts",
        "btn_match_summary": "Match Summary",
        "btn_new_match_short": "New Match",
        "court_status_default": "Click a player to log an action",
        "court_status_selected": "#{num} {name} — choose an action below",
        "court_err_diff_team": "Cannot swap players from different teams!",
        "court_err_wrong_side": "Player belongs to the other team!",
        "btn_rotate1": "Rotate 1",
        "btn_undo": "Undo last action",
        "btn_log_action": "Log action",
        "btn_manual_action": "Manual entry",
        "manual_pick_player": "Choose a team and player",
        "manual_status": "Manual entry: player → action → result",
        "manual_select_error": "Choose a team and player first.",
        "btn_close": "Close",
        "action_picker_title": "Log an action",
        "action_picker_prompt": "What did this player do?",
        "panel_action_title": "Log an action",
        "panel_team": "Team",
        "panel_player": "Player",
        "panel_action": "Action",
        "panel_result": "Result",
        "btn_record_action": "Record action",
        "err_duplicate_number": "Player numbers must be unique within a team.",
        "err_same_team_names": "Team names must be different.",
        "err_starter_duplicate": "A player cannot occupy two starting positions.",
        "live_stats_title": "Stats & Rating",
        "col_team": "Team",
        "col_num": "#",
        "col_name": "Player",
        "col_pos": "Pos",
        "col_att": "Att",
        "col_att_k": "Kill",
        "col_blk": "Blk",
        "col_blk_k": "Stuff",
        "col_srv": "Rec",
        "col_srv_ace": "Ace",
        "col_rtg": "Rating",
        "summary_tab": "Match Summary",
        "summary_title": "Match Summary: {t1} vs {t2} ({s1}:{s2})",
        "mvp_banner": "MATCH MVP (BEST PLAYER)",
        "btn_download_report": "Download Match SUMMARY",
        "field_summary_title": "On-Court Lineup",
        "sum_col_num": "#",
        "sum_col_name": "Name",
        "sum_col_pts": "Pts",
        "sum_col_rtg": "Rating",
        "sum_col_eff": "Eff. %",
        "demo_log": "Demo match started. Score 0:0.",
        "test_log": "Test match generated",
        "set_finished": "SET {s} FINISHED ({a}:{b})",
        "def_t1": "Team A",
        "def_t2": "Team B",
        "def_p1": ["Setter 1", "Outside Hitter 2", "Opposite 3", "Middle Blocker 4", "Middle Blocker 6", "Libero 7", "Outside Hitter 9"],
        "def_p2": ["Middle Blocker G1", "Outside Hitter G3", "Middle Blocker G5", "Outside Hitter G6", "Libero G7", "Opposite G9", "Setter G10"],
    },
    "TR": {
        "app_title": "VolleyStats • Scoutboard",
        "menu_title": "VolleyStats • Scoutboard",
        "menu_sub": "Voleybol Maç Analizi ve İstatistik",
        "btn_new_match": "Yeni Maç Oluştur",
        "btn_demo": "Demo Maç (Canlı)",
        "btn_test_summary": "Test Oyunu (Özet Görünümü)",
        "btn_import": "Maçı İçe Aktar (.dvw / .vsm)",
        "btn_export": "Maçı Dışa Aktar (.dvw)",
        "btn_back_menu": "Ana Menüye Dön",
        "tab_menu": "Ana Menü",
        "tab_rosters": "Takım ve Oyuncu Ayarları",
        "rosters_title": "Takım A (Kadro / Diziliş)",
        "roster_panel_title": "Kadrolar",
        "lbl_team1": "Takım 1",
        "lbl_team2": "Takım 2",
        "lbl_num": "Numara",
        "lbl_name": "Oyuncu Adı",
        "lbl_pos": "Mevki",
        "btn_add_player": "Oyuncu Ekle",
        "btn_team_database": "Kadroyu içe aktar (.dvw / .vsm)",
        "team_db_title": "Maç dosyasından kadro içe aktar",
        "team_db_import": "Kadroyu geçerli takıma yükle",
        "team_db_hint": "Bir DataVolley veya VolleyStation dosyası açıp geçerli taraf için takımı seçin.",
        "btn_edit_player": "Düzenle",
        "btn_delete_player": "Sil",
        "btn_start_from_roster": "Maçı Başlat",
        "btn_select_starters": "İlk Altıyı Seç",
        "edit_title": "Oyuncuyu Düzenle",
        "edit_header": "Oyuncu Bilgilerini Düzenle",
        "btn_save": "Kaydet",
        "err_empty_name": "Oyuncu adı boş olamaz!",
        "err_num_int": "Forma numarası bir sayı olmalıdır!",
        "starters_title": "İlk Altı Kadrosu (Her takımdan 6 oyuncu)",
        "starters_header": "Daireye tıklayın ve listeden oyuncu seçin",
        "setter_start_zone": "Pasör başlangıç bölgesi (S):",
        "btn_next_team": "İleri →",
        "btn_confirm_starters": "Onayla ve Maça Başla →",
        "err_starters_count": "Her takımda tam olarak 6 başlangıç oyuncusu olmalıdır!\n(Takım 1: {c1}, Takım 2: {c2})",
        "codes_title": "Maç akışı",
        "cheatsheet_title": "Komut Rehberi",
        "cheatsheet_text": (
            "H9A#(G64R=) — #9 sayı (#64 karş. hatası)\n"
            "H9A=(G64B#) — #64 blok sayısı\n"
            "5A# / 5A= / 5A — hücum\n"
            "4B# / 4B= — blok sayısı / hata\n"
            "2S# / 2S= — ace / servis hatası\n"
            "A=/B=/S=/R= — hata rakibe sayı verir\n"
            "7R# / 7R+ / 7R= — manşet (R# en iyi)\n"
            "1P# / 1P= — iyi / hatalı pas\n"
            "H12C15 — ev sahibi takımda değişiklik\n"
            "G12C15 — konuk takımda değişiklik\n"
            "Aynı numaralarda H/G kullanın; 1:/2: da geçerlidir"
        ),
        "input_hint": "Kod (örn. H9A#; H/G ev sahibi/konuk takımı seçer)",
        "err_ambiguous_player": "Oyuncu bulunamadı veya forma numarası belirsiz. Ev sahibi için H, konuk için G kullanın.",
        "btn_pts": "Pts",
        "btn_match_summary": "Maç Özeti",
        "btn_new_match_short": "Yeni Maç",
        "court_status_default": "İşlem kaydetmek için oyuncuya tıkla",
        "court_status_selected": "#{num} {name} — aşağıdan işlem seç",
        "court_err_diff_team": "Farklı takımların oyuncuları değiştirilemez!",
        "court_err_wrong_side": "Oyuncu diğer takıma ait!",
        "btn_rotate1": "Döndür 1",
        "btn_undo": "Son işlemi geri al",
        "btn_log_action": "Hareket ekle",
        "btn_manual_action": "Manuel giriş",
        "manual_pick_player": "Takım ve oyuncu seç",
        "manual_status": "Manuel giriş: oyuncu → işlem → sonuç",
        "manual_select_error": "Önce takım ve oyuncu seçin.",
        "btn_close": "Kapat",
        "action_picker_title": "Hareket kaydet",
        "action_picker_prompt": "Bu oyuncu ne yaptı?",
        "panel_action_title": "Hareket kaydet",
        "panel_team": "Takım",
        "panel_player": "Oyuncu",
        "panel_action": "Hareket",
        "panel_result": "Sonuç",
        "btn_record_action": "Hareketi kaydet",
        "err_duplicate_number": "Bir takımda oyuncu numaraları tekrarlanamaz.",
        "err_same_team_names": "Takım adları farklı olmalıdır.",
        "err_starter_duplicate": "Bir oyuncu iki başlangıç pozisyonunu alamaz.",
        "live_stats_title": "İstatistik ve Puan",
        "col_team": "Tak.",
        "col_num": "No",
        "col_name": "Oyuncu",
        "col_pos": "Mev",
        "col_att": "Hüc.",
        "col_att_k": "Sayı",
        "col_blk": "Blk.",
        "col_blk_k": "Blok",
        "col_srv": "Kar.",
        "col_srv_ace": "Ace",
        "col_rtg": "Puan",
        "summary_tab": "Maç Özeti",
        "summary_title": "Maç Özeti: {t1} vs {t2} ({s1}:{s2})",
        "mvp_banner": "MAÇIN EN DEĞERLİ OYUNCUSU (MVP)",
        "btn_download_report": "Maç ÖZETİNİ İndir",
        "field_summary_title": "Sahadaki Diziliş",
        "sum_col_num": "No",
        "sum_col_name": "İsim",
        "sum_col_pts": "Sayı",
        "sum_col_rtg": "Puan",
        "sum_col_eff": "Verim %",
        "demo_log": "Demo maç başlatıldı. Skor 0:0.",
        "test_log": "Test maçı oluşturuldu",
        "set_finished": "{s}. SET TAMAMLANDI ({a}:{b})",
        "def_t1": "Takım A",
        "def_t2": "Takım B",
        "def_p1": ["Pasör 1", "Smaçör 2", "Pasör Çaprazı 3", "Orta Oyuncu 4", "Orta Oyuncu 6", "Libero 7", "Smaçör 9"],
        "def_p2": ["Orta Oyuncu G1", "Smaçör G3", "Orta Oyuncu G5", "Smaçör G6", "Libero G7", "Pasör Çaprazı G9", "Pasör G10"],
    },
}

# Схема 5–1: связующий и диагональный, два доигровщика и два
# центральных стоят друг напротив друга по ротации (1/4, 2/5, 3/6).
BASE_ROLES_Z1_TO_Z6 = ["S", "OH", "MB", "OP", "OH", "MB"]


def get_rotated_roles(setter_zone_1_to_6):
    """Роли схемы 5–1; либеро может заменить центрального только в задней линии."""
    target_idx = max(0, min(5, setter_zone_1_to_6 - 1))
    s_idx = BASE_ROLES_Z1_TO_Z6.index("S")
    shift = (target_idx - s_idx) % 6
    roles = BASE_ROLES_Z1_TO_Z6[-shift:] + BASE_ROLES_Z1_TO_Z6[:-shift] if shift else list(BASE_ROLES_Z1_TO_Z6)
    return ["L/MB" if role == "MB" and zone in (1, 5, 6) else role
            for zone, role in enumerate(roles, start=1)]


def empty_stats():
    return {
        "att_tot": 0, "att_pts": 0, "att_err": 0,
        "blk_tot": 0, "blk_pts": 0, "blk_err": 0,
        "srv_tot": 0, "srv_pts": 0, "srv_err": 0,
        "rec_tot": 0, "rec_sharp": 0, "rec_prf": 0, "rec_err": 0,
        "pass_tot": 0, "pass_prf": 0, "pass_err": 0,
    }


def _total_actions(stats):
    return (
        stats.get("att_tot", 0)
        + stats.get("blk_tot", 0)
        + stats.get("srv_tot", 0)
        + stats.get("rec_tot", 0)
        + stats.get("pass_tot", 0)
    )


def calculate_player_rating(stats, team_won_match=False, pos="OH"):
    total_act = _total_actions(stats)
    if total_act == 0:
        return round(5.0 + (0.25 if team_won_match else 0.0), 1)

    att_tot = stats.get("att_tot", 0)
    att_pts = stats.get("att_pts", 0)
    att_err = stats.get("att_err", 0)

    blk_tot = stats.get("blk_tot", 0)
    blk_pts = stats.get("blk_pts", 0)
    blk_err = stats.get("blk_err", 0)

    srv_tot = stats.get("srv_tot", 0)
    srv_pts = stats.get("srv_pts", 0)
    srv_err = stats.get("srv_err", 0)

    rec_tot = stats.get("rec_tot", 0)
    rec_sharp = stats.get("rec_sharp", 0)
    rec_prf = stats.get("rec_prf", 0)
    rec_err = stats.get("rec_err", 0)

    pass_tot = stats.get("pass_tot", 0)
    pass_prf = stats.get("pass_prf", 0)
    pass_err = stats.get("pass_err", 0)

    base = 5.0
    if pos == "L":
        base = 5.2
    elif pos == "S":
        base = 5.1

    att_neutral = max(0, att_tot - att_pts - att_err)
    att_eff = (att_pts / att_tot) if att_tot > 0 else 0.0
    att_score = (
        att_pts * 0.45
        + att_neutral * 0.05
        + (att_eff - 0.35) * min(att_tot, 15) * 0.06
        - att_err * 0.45
    )

    blk_neutral = max(0, blk_tot - blk_pts - blk_err)
    blk_score = blk_pts * 0.50 + blk_neutral * 0.06 - blk_err * 0.40

    srv_neutral = max(0, srv_tot - srv_pts - srv_err)
    srv_score = srv_pts * 0.45 + srv_neutral * 0.04 - srv_err * 0.35

    rec_neutral = max(0, rec_tot - rec_sharp - rec_prf - rec_err)
    rec_weight = 0.28 if pos == "L" else 0.22
    rec_score = (
        rec_sharp * (rec_weight + 0.10)
        + rec_prf * rec_weight
        + rec_neutral * 0.03
        - rec_err * (0.50 if pos == "L" else 0.42)
    )

    pass_neutral = max(0, pass_tot - pass_prf - pass_err)
    pass_weight = 0.22 if pos == "S" else 0.14
    pass_score = pass_prf * pass_weight + pass_neutral * 0.03 - pass_err * 0.35

    role_penalty = 0.0
    if pos == "L" and att_tot > 0:
        role_penalty += att_tot * 0.45
    elif pos == "S" and att_tot >= 4 and att_pts == 0:
        role_penalty += (att_tot - 3) * 0.15

    win_bonus = 0.35 if team_won_match else 0.0

    rating = (
        base
        + att_score
        + blk_score
        + srv_score
        + rec_score
        + pass_score
        - role_penalty
        + win_bonus
    )
    return round(max(3.5, min(10.0, rating)), 1)


def get_player_efficiency(stats):
    att_tot = stats.get("att_tot", 0)
    blk_tot = stats.get("blk_tot", 0)
    rec_tot = stats.get("rec_tot", 0)
    pass_tot = stats.get("pass_tot", 0)

    total_actions = att_tot + blk_tot + rec_tot + pass_tot
    if total_actions == 0:
        return 0.0

    positive_actions = (
        stats.get("att_pts", 0)
        + stats.get("blk_pts", 0)
        + stats.get("rec_sharp", 0)
        + stats.get("rec_prf", 0)
        + stats.get("pass_prf", 0)
    )
    return (positive_actions / total_actions) * 100


def generate_random_stats(pos):
    s = empty_stats()
    if pos == "L":
        s["rec_tot"] = random.randint(18, 35)
        s["rec_sharp"] = random.randint(2, max(2, s["rec_tot"] // 4))
        s["rec_prf"] = random.randint(int(s["rec_tot"] * 0.35), max(int(s["rec_tot"] * 0.35), int(s["rec_tot"] * 0.75) - s["rec_sharp"]))
        s["rec_err"] = random.randint(0, max(1, s["rec_tot"] - s["rec_sharp"] - s["rec_prf"]))
        s["pass_tot"] = random.randint(4, 14)
        s["pass_prf"] = random.randint(0, s["pass_tot"])
        s["pass_err"] = random.randint(0, max(0, s["pass_tot"] - s["pass_prf"]))
        return s

    ranges = {
        "S":  ((2, 6), (3, 8), 4, 2, (12, 24), 4, (0, 2), False),
        "MB": ((10, 22), (6, 15), 7, 3, (10, 20), 3, (0, 3), False),
        "OP": ((25, 45), (4, 10), 5, 2, (14, 25), 5, (0, 3), False),
        "OH": ((20, 38), (3, 8), 4, 2, (12, 22), 4, (15, 32), True),
    }
    att_r, blk_r, max_bp, max_be, srv_r, max_sp, rec_r, has_rec = ranges.get(pos, ranges["OH"])
    s["att_tot"] = random.randint(*att_r)
    s["att_pts"] = random.randint(int(s["att_tot"] * 0.35), int(s["att_tot"] * 0.7))
    s["att_err"] = random.randint(0 if pos in ("S", "MB") else 1, max(1 if pos in ("S", "MB") else 2, int((s["att_tot"] - s["att_pts"]) * 0.5)))
    s["blk_tot"] = random.randint(*blk_r)
    s["blk_pts"] = random.randint(0 if pos in ("S", "OP", "OH") else 1, min(max_bp, s["blk_tot"]))
    s["blk_err"] = random.randint(0, min(max_be, s["blk_tot"] - s["blk_pts"]))
    s["srv_tot"] = random.randint(*srv_r)
    s["srv_pts"] = random.randint(0, max_sp)
    s["srv_err"] = random.randint(0 if pos in ("S", "MB") else 1, max_sp)
    s["rec_tot"] = random.randint(*rec_r)
    if has_rec and s["rec_tot"] > 0:
        s["rec_sharp"] = random.randint(1, max(1, s["rec_tot"] // 5))
        s["rec_prf"] = random.randint(int(s["rec_tot"] * 0.25), max(int(s["rec_tot"] * 0.25), int(s["rec_tot"] * 0.65) - s["rec_sharp"]))
        s["rec_err"] = random.randint(0, max(1, int((s["rec_tot"] - s["rec_sharp"] - s["rec_prf"]) * 0.4)))
    if pos == "S":
        s["pass_tot"] = random.randint(25, 55)
        s["pass_prf"] = random.randint(int(s["pass_tot"] * 0.5), s["pass_tot"])
        s["pass_err"] = random.randint(0, max(1, (s["pass_tot"] - s["pass_prf"]) // 2))
    return s


def _draw_smooth_player_token(canvas, cx, cy, num, pos_or_rtg, team_idx, is_selected=False, is_mvp=False, compact=False):
    rx = 20 if compact else 24
    ry = 17 if compact else 20

    if team_idx == 1:
        halo_c = "#fecdd3" if not (is_selected or is_mvp) else "#fda4af"
        base_c = "#be123c" if is_mvp else "#e11d48"
        top_c = "#fb7185" if is_mvp else "#f43f5e"
        sub_c = "#fff1f2"
    else:
        halo_c = "#bfdbfe" if not (is_selected or is_mvp) else "#93c5fd"
        base_c = "#1d4ed8" if is_mvp else "#2563eb"
        top_c = "#60a5fa" if is_mvp else "#3b82f6"
        sub_c = "#eff6ff"

    ring_c = "#18181b" if is_selected else ("#fef08a" if is_mvp else "#ffffff")
    ring_w = 2 if (is_selected or is_mvp) else 1

    canvas.create_oval(cx - rx - 3, cy - ry - 3, cx + rx + 3, cy + ry + 4, fill=halo_c, outline="")
    canvas.create_oval(cx - rx, cy - ry + 1, cx + rx, cy + ry + 1, fill=base_c, outline=ring_c, width=ring_w)
    canvas.create_oval(cx - rx + 1, cy - ry + 1, cx + rx - 1, cy + ry - 4, fill=top_c, outline="")

    num_font = ("Segoe UI", 9 if compact else 10, "bold")
    sub_font = ("Segoe UI", 8, "bold")

    if compact:
        canvas.create_text(cx, cy, text=str(num), fill="#ffffff", font=num_font)
    else:
        canvas.create_text(cx, cy - 6, text=f"#{num}", fill="#ffffff", font=num_font)
        canvas.create_text(cx, cy + 7, text=str(pos_or_rtg), fill=sub_c, font=sub_font)


def draw_court_diagram(canvas, x0, y0, x1, y1, t1_rot, t2_rot, t1_players, t2_players,
                       t1_won=False, t2_won=False, mvp_key=None, t1_name="", t2_name="", selected=None, compact=False, horizontal=False):
    canvas.delete("all")
    pad_x = 12 if not compact else 8
    pad_y = 10 if not compact else 6
    canvas.create_rectangle(x0, y0, x1, y1, fill="#0ea5e9", outline="#0284c7", width=2)

    cx0, cy0 = x0 + pad_x, y0 + pad_y
    cx1, cy1 = x1 - pad_x, y1 - pad_y
    cw, ch = cx1 - cx0, cy1 - cy0

    canvas.create_rectangle(cx0, cy0, cx1, cy1, fill="#fdba74", outline="#ffffff", width=2)

    t1_coords = {}
    t2_coords = {}

    if horizontal:
        net_x = cx0 + cw * 0.50
        atk_t1_x = net_x - cw * 0.15
        atk_t2_x = net_x + cw * 0.15
        canvas.create_line(atk_t1_x, cy0, atk_t1_x, cy1, fill="#ffffff", width=2, dash=(4, 2))
        canvas.create_line(atk_t2_x, cy0, atk_t2_x, cy1, fill="#ffffff", width=2, dash=(4, 2))
        canvas.create_line(net_x, cy0 - 5, net_x, cy1 + 5, fill="#18181b", width=3)

        front_t1_x = net_x - cw * 0.075
        back_t1_x = cx0 + cw * 0.15
        front_t2_x = net_x + cw * 0.075
        back_t2_x = cx1 - cw * 0.15

        y_top = cy0 + ch * 0.22
        y_mid = cy0 + ch * 0.52
        y_bot = cy0 + ch * 0.82

        t1_zone_pos = {
            0: (back_t1_x, y_bot),
            1: (front_t1_x, y_bot),
            2: (front_t1_x, y_mid),
            3: (front_t1_x, y_top),
            4: (back_t1_x, y_top),
            5: (back_t1_x, y_mid),
        }
        t2_zone_pos = {
            0: (back_t2_x, y_top),
            1: (front_t2_x, y_top),
            2: (front_t2_x, y_mid),
            3: (front_t2_x, y_bot),
            4: (back_t2_x, y_bot),
            5: (back_t2_x, y_mid),
        }
    else:
        net_y = cy0 + ch * 0.50
        atk_t1_y = net_y - ch * 0.15
        atk_t2_y = net_y + ch * 0.15
        canvas.create_line(cx0, atk_t1_y, cx1, atk_t1_y, fill="#ffffff", width=2, dash=(4, 2))
        canvas.create_line(cx0, atk_t2_y, cx1, atk_t2_y, fill="#ffffff", width=2, dash=(4, 2))
        canvas.create_line(cx0 - 6, net_y, cx1 + 6, net_y, fill="#18181b", width=3)

        front_t1_y = net_y - ch * 0.08
        back_t1_y = cy0 + ch * 0.16
        front_t2_y = net_y + ch * 0.08
        back_t2_y = cy1 - ch * 0.16

        x_left = cx0 + cw * 0.22
        x_mid = cx0 + cw * 0.50
        x_right = cx0 + cw * 0.78

        t1_zone_pos = {
            0: (x_right, back_t1_y),
            1: (x_right, front_t1_y),
            2: (x_mid, front_t1_y),
            3: (x_left, front_t1_y),
            4: (x_left, back_t1_y),
            5: (x_mid, back_t1_y),
        }
        t2_zone_pos = {
            0: (x_left, back_t2_y),
            1: (x_left, front_t2_y),
            2: (x_mid, front_t2_y),
            3: (x_right, front_t2_y),
            4: (x_right, back_t2_y),
            5: (x_mid, back_t2_y),
        }

    for z_idx in range(6):
        num1 = t1_rot[z_idx] if z_idx < len(t1_rot) else ""
        x1_p, y1_p = t1_zone_pos[z_idx]
        t1_coords[z_idx] = (x1_p, y1_p, num1)
        if not compact:
            canvas.create_text(x1_p, y1_p - 25, text=f"Z{z_idx + 1}", fill="#7c2d12", font=("Segoe UI", 7, "bold"))
        if num1 in t1_players:
            p1 = t1_players[num1]
            rtg1 = f"{calculate_player_rating(p1['stats'], t1_won, p1.get('pos', 'OH')):.1f}"
            _draw_smooth_player_token(
                canvas, x1_p, y1_p, num1, rtg1, team_idx=1,
                is_selected=(selected == (t1_name, num1)),
                is_mvp=(mvp_key == (t1_name, num1)),
                compact=compact,
            )

        num2 = t2_rot[z_idx] if z_idx < len(t2_rot) else ""
        x2_p, y2_p = t2_zone_pos[z_idx]
        t2_coords[z_idx] = (x2_p, y2_p, num2)
        if not compact:
            canvas.create_text(x2_p, y2_p - 25, text=f"Z{z_idx + 1}", fill="#7c2d12", font=("Segoe UI", 7, "bold"))
        if num2 in t2_players:
            p2 = t2_players[num2]
            rtg2 = f"{calculate_player_rating(p2['stats'], t2_won, p2.get('pos', 'OH')):.1f}"
            _draw_smooth_player_token(
                canvas, x2_p, y2_p, num2, rtg2, team_idx=2,
                is_selected=(selected == (t2_name, num2)),
                is_mvp=(mvp_key == (t2_name, num2)),
                compact=compact,
            )

    return t1_coords, t2_coords


class EditPlayerDialog(ctk.CTkToplevel):
    def __init__(self, parent, current_num, current_name, current_pos, callback):
        super().__init__(parent)
        self.tr = parent.tr
        self.title(self.tr("edit_title"))
        self.geometry("380x280")
        self.configure(fg_color="#f4f4f5")
        self.transient(parent)
        self.grab_set()
        self.callback = callback

        card = ctk.CTkFrame(self, fg_color="#ffffff", corner_radius=16)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(card, text=self.tr("edit_header"), font=("Segoe UI", 13, "bold"), text_color="#e11d48").pack(anchor="w", padx=20, pady=(16, 10))

        ctk.CTkLabel(card, text=self.tr("lbl_num"), font=("Segoe UI", 11), text_color="#71717a").pack(anchor="w", padx=20)
        self.num_entry = ctk.CTkEntry(card, font=("Segoe UI", 12), height=32, fg_color="#f4f4f5", text_color="#18181b", border_color="#e4e4e7")
        self.num_entry.insert(0, str(current_num))
        self.num_entry.pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkLabel(card, text=self.tr("lbl_name"), font=("Segoe UI", 11), text_color="#71717a").pack(anchor="w", padx=20)
        self.name_entry = ctk.CTkEntry(card, font=("Segoe UI", 12), height=32, fg_color="#f4f4f5", text_color="#18181b", border_color="#e4e4e7")
        self.name_entry.insert(0, current_name)
        self.name_entry.pack(fill="x", padx=20, pady=(0, 8))

        ctk.CTkLabel(card, text=self.tr("lbl_pos"), font=("Segoe UI", 11), text_color="#71717a").pack(anchor="w", padx=20)
        self.pos_combo = ctk.CTkComboBox(card, values=["S", "MB", "OH", "OP", "L"], height=32, fg_color="#f4f4f5", border_color="#e4e4e7", button_color="#e11d48")
        self.pos_combo.set(current_pos if current_pos in ["S", "MB", "OH", "OP", "L"] else "OH")
        self.pos_combo.pack(fill="x", padx=20, pady=(0, 16))

        ctk.CTkButton(card, text=self.tr("btn_save"), height=36, font=("Segoe UI", 12, "bold"),
                      fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff", command=self.save).pack(padx=20, pady=(0, 16))

    def save(self):
        try:
            new_num = int(self.num_entry.get().strip())
            new_name = self.name_entry.get().strip()
            new_pos = self.pos_combo.get().strip()
            if not new_name:
                messagebox.showerror("Error", self.tr("err_empty_name"))
                return
            self.callback(new_num, new_name, new_pos)
            self.destroy()
        except ValueError:
            messagebox.showerror("Error", self.tr("err_num_int"))


class ActionEntryDialog(ctk.CTkToplevel):
    """Human-friendly action picker opened for a selected player."""

    ACTIONS = {
        "RU": [
            ("A", "#", "Атака: забил", "Очко в атаке"),
            ("A", "=", "Ошибка атаки", "Очко сопернику"),
            ("A", "", "Атака в игре", "Без очка"),
            ("B", "#", "Блок-очко", "Очко блоком"),
            ("B", "=", "Ошибка блока", "Очко сопернику"),
            ("S", "#", "Эйс", "Очко подачей"),
            ("S", "=", "Ошибка подачи", "Очко сопернику"),
            ("S", "", "Подача в игре", "Без очка"),
            ("R", "#", "Отличный приём", "Самая высокая оценка"),
            ("R", "+", "Хороший приём", "Позитивный приём"),
            ("R", "=", "Ошибка приёма", "Очко сопернику"),
            ("P", "#", "Точный пас", "Качественная передача"),
            ("P", "=", "Неточный пас", "Ошибка передачи"),
        ],
        "EN": [
            ("A", "#", "Attack kill", "Point for attack"),
            ("A", "=", "Attack error", "Point to opponent"),
            ("A", "", "Attack in play", "No point"),
            ("B", "#", "Block point", "Point by block"),
            ("B", "=", "Block error", "Point to opponent"),
            ("S", "#", "Ace", "Point by serve"),
            ("S", "=", "Serve error", "Point to opponent"),
            ("S", "", "Serve in play", "No point"),
            ("R", "#", "Perfect reception", "Top rating"),
            ("R", "+", "Positive reception", "Good reception"),
            ("R", "=", "Reception error", "Point to opponent"),
            ("P", "#", "Good set", "Accurate pass"),
            ("P", "=", "Bad set", "Passing error"),
        ],
        "TR": [
            ("A", "#", "Hücum sayısı", "Hücumdan sayı"),
            ("A", "=", "Hücum hatası", "Rakibe sayı"),
            ("A", "", "Hücum devam ediyor", "Sayı yok"),
            ("B", "#", "Blok sayısı", "Bloktan sayı"),
            ("B", "=", "Blok hatası", "Rakibe sayı"),
            ("S", "#", "Ace", "Servisten sayı"),
            ("S", "=", "Servis hatası", "Rakibe sayı"),
            ("S", "", "Servis oyunda", "Sayı yok"),
            ("R", "#", "Mükemmel manşet", "En yüksek not"),
            ("R", "+", "Olumlu manşet", "İyi karşılama"),
            ("R", "=", "Manşet hatası", "Rakibe sayı"),
            ("P", "#", "İyi pas", "Hassas pas"),
            ("P", "=", "Hatalı pas", "Pas hatası"),
        ],
    }

    def __init__(self, parent, team_name, player_num, player, callback):
        super().__init__(parent)
        self.tr = parent.tr
        self.title(self.tr("action_picker_title"))
        self.geometry("560x720")
        self.resizable(False, False)
        self.configure(fg_color="#f4f4f5")
        self.transient(parent)
        self.grab_set()
        self.callback = callback

        header = ctk.CTkFrame(self, fg_color="#111827", corner_radius=14)
        header.pack(fill="x", padx=16, pady=(16, 10))
        ctk.CTkLabel(header, text=f"#{player_num}  {player['name']}", font=("Segoe UI", 17, "bold"), text_color="#ffffff").pack(anchor="w", padx=16, pady=(13, 2))
        ctk.CTkLabel(header, text=f"{team_name}  ·  {player.get('pos', 'OH')}", font=("Segoe UI", 11), text_color="#cbd5e1").pack(anchor="w", padx=16, pady=(0, 12))
        ctk.CTkLabel(self, text=self.tr("action_picker_prompt"), font=("Segoe UI", 12, "bold"), text_color="#374151").pack(anchor="w", padx=18, pady=(0, 6))

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        actions = self.ACTIONS.get(getattr(parent, "lang", "RU"), self.ACTIONS["RU"])
        for index, (skill, grade, title, hint) in enumerate(actions):
            row, col = divmod(index, 2)
            accent = "#e11d48" if skill in ("A", "B", "S") else "#2563eb" if skill == "R" else "#0f766e"
            button = ctk.CTkButton(
                grid,
                text=f"{title}\n{hint}",
                height=66,
                corner_radius=12,
                anchor="w",
                font=("Segoe UI", 11, "bold"),
                fg_color="#ffffff",
                hover_color="#e7eaf0",
                text_color="#111827",
                border_width=1,
                border_color="#e5e7eb",
                command=lambda s=skill, g=grade: self._choose(s, g),
            )
            button.grid(row=row, column=col, sticky="ew", padx=4, pady=4)
            button.configure(border_color=accent)
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(self, text=self.tr("btn_close"), height=34, corner_radius=9,
                      fg_color="transparent", hover_color="#e5e7eb", text_color="#4b5563",
                      command=self.destroy).pack(fill="x", padx=16, pady=(0, 14))

    def _choose(self, skill, grade):
        self.destroy()
        self.callback(skill, grade)


class StarterSelectionDialog(ctk.CTkToplevel):
    """Интерактивный выбор стартовой шестёрки с проверкой позиции (зелёный/красный)
    и пошаговым переходом: Команда 1 -> 'Далее →' -> Команда 2 -> 'Подтвердить и начать матч →'."""

    def __init__(self, parent, t1_name, t1_players, t2_name, t2_players):
        super().__init__(parent)
        self.tr = parent.tr
        self.lang = getattr(parent, "lang", "RU")
        self.title(self.tr("starters_title"))
        self.geometry("920x680")
        self.configure(fg_color="#f4f4f5")
        self.transient(parent)
        self.grab_set()

        self.t1_name = t1_name
        self.t2_name = t2_name
        self.rosters = {
            1: list(t1_players),
            2: list(t2_players),
        }
        self.active_team = 1
        self.setter_zone = {1: 1, 2: 1}
        self.selected_by_team = {
            1: [None] * 6,
            2: [None] * 6,
        }
        self.slot_coords = {}
        self.active_dropdown = None

        self.t1_result = []
        self.t2_result = []
        self.canceled = True

        self._build_ui()
        self._sync_action_button()
        self._redraw_court()

    def _build_ui(self):
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=16, pady=14)

        top_bar = ctk.CTkFrame(main, fg_color="#ffffff", corner_radius=12, height=48)
        top_bar.pack(fill="x", pady=(0, 10))
        top_bar.pack_propagate(False)

        ctk.CTkLabel(top_bar, text=self.tr("starters_header"), font=("Segoe UI", 13, "bold"), text_color="#18181b").pack(side="left", padx=14)

        self.team_seg = ctk.CTkSegmentedButton(
            top_bar,
            values=[f"1: {self.t1_name}", f"2: {self.t2_name}"],
            command=self._on_team_switch,
            fg_color="#f4f4f5",
            selected_color="#e11d48",
            selected_hover_color="#be123c",
            unselected_color="#f4f4f5",
            text_color="#18181b",
            font=("Segoe UI", 11, "bold"),
        )
        self.team_seg.set(f"1: {self.t1_name}")
        self.team_seg.pack(side="right", padx=12, pady=8)

        court_card = ctk.CTkFrame(main, fg_color="#ffffff", corner_radius=14)
        court_card.pack(fill="both", expand=True, pady=(0, 10))

        self.court_canvas = ctk.CTkCanvas(court_card, bg="#ffffff", highlightthickness=0)
        self.court_canvas.pack(fill="both", expand=True, padx=14, pady=12)
        self.court_canvas.bind("<Configure>", lambda e: self._redraw_court())
        self.court_canvas.bind("<Button-1>", self._on_canvas_click)

        bottom_bar = ctk.CTkFrame(main, fg_color="#ffffff", corner_radius=12)
        bottom_bar.pack(fill="x", pady=(0, 8))

        setter_row = ctk.CTkFrame(bottom_bar, fg_color="transparent")
        setter_row.pack(fill="x", padx=14, pady=10)

        ctk.CTkLabel(setter_row, text=self.tr("setter_start_zone"), font=("Segoe UI", 12, "bold"), text_color="#18181b").pack(side="left", padx=(0, 10))

        self.zone_seg = ctk.CTkSegmentedButton(
            setter_row,
            values=["Z1", "Z2", "Z3", "Z4", "Z5", "Z6"],
            command=self._on_setter_zone_change,
            fg_color="#f4f4f5",
            selected_color="#e11d48",
            selected_hover_color="#be123c",
            unselected_color="#f4f4f5",
            text_color="#18181b",
            font=("Segoe UI", 11, "bold"),
        )
        self.zone_seg.set("Z1")
        self.zone_seg.pack(side="left")

        self.action_btn = ctk.CTkButton(
            main,
            text=self.tr("btn_confirm_starters"),
            height=42,
            corner_radius=10,
            font=("Segoe UI", 13, "bold"),
            fg_color="#e11d48",
            hover_color="#be123c",
            text_color="#ffffff",
            command=self._on_action_click,
        )
        self.action_btn.pack(fill="x")

    @staticmethod
    def _is_role_match(player_pos, slot_role):
        if slot_role == "L/MB":
            return player_pos in ("L", "MB")
        return player_pos == slot_role

    def _sync_action_button(self):
        if self.active_team == 1:
            self.action_btn.configure(text=self.tr("btn_next_team"))
        else:
            self.action_btn.configure(text=self.tr("btn_confirm_starters"))

    def _close_dropdown(self):
        if self.active_dropdown is not None and self.active_dropdown.winfo_exists():
            self.active_dropdown.destroy()
        self.active_dropdown = None

    def _on_team_switch(self, val):
        self._close_dropdown()
        self.active_team = 1 if val.startswith("1:") else 2
        self.zone_seg.set(f"Z{self.setter_zone[self.active_team]}")
        self._sync_action_button()
        self._redraw_court()

    def _on_setter_zone_change(self, val):
        self._close_dropdown()
        zone_num = int(val.replace("Z", ""))
        old_zone = self.setter_zone[self.active_team]
        if zone_num == old_zone:
            return
        self.setter_zone[self.active_team] = zone_num
        diff = (zone_num - old_zone) % 6
        sel = self.selected_by_team[self.active_team]
        if diff:
            self.selected_by_team[self.active_team] = sel[-diff:] + sel[:-diff]
            # При смене зоны связующего либеро не может перейти в переднюю линию.
            positions = {str(num): pos for num, _name, pos in self.rosters[self.active_team]}
            rotated = self.selected_by_team[self.active_team]
            for idx in (1, 2, 3):  # Z2, Z3, Z4
                if positions.get(rotated[idx]) == "L":
                    rotated[idx] = None
        self._redraw_court()

    def _redraw_court(self):
        c = self.court_canvas
        if not c.winfo_exists():
            return
        c.delete("all")
        w = max(300, c.winfo_width())
        h = max(240, c.winfo_height())

        pad_x, pad_y = 20, 16
        c.create_rectangle(pad_x, pad_y, w - pad_x, h - pad_y, fill="#0ea5e9", outline="#0284c7", width=2)

        cx0, cy0 = pad_x + 14, pad_y + 12
        cx1, cy1 = w - pad_x - 14, h - pad_y - 12
        cw, ch = cx1 - cx0, cy1 - cy0
        c.create_rectangle(cx0, cy0, cx1, cy1, fill="#fdba74", outline="#ffffff", width=2)

        net_y = cy0 + ch * 0.24
        atk_y = cy0 + ch * 0.48
        c.create_line(cx0 - 6, net_y, cx1 + 6, net_y, fill="#18181b", width=3)
        c.create_line(cx0, atk_y, cx1, atk_y, fill="#ffffff", width=2, dash=(5, 3))

        x_left = cx0 + cw * 0.20
        x_mid = cx0 + cw * 0.50
        x_right = cx0 + cw * 0.80
        y_front = cy0 + ch * 0.36
        y_back = cy0 + ch * 0.74

        zone_xy = {
            0: (x_right, y_back),   # Z1
            1: (x_right, y_front),  # Z2
            2: (x_mid, y_front),    # Z3
            3: (x_left, y_front),   # Z4
            4: (x_left, y_back),    # Z5
            5: (x_mid, y_back),     # Z6
        }

        roles = get_rotated_roles(self.setter_zone[self.active_team])
        players_map = {str(num): (name, pos) for num, name, pos in self.rosters[self.active_team]}
        picked_nums = self.selected_by_team[self.active_team]

        self.slot_coords.clear()
        rx, ry = 34, 28

        for idx in range(6):
            zx, zy = zone_xy[idx]
            role_lbl = roles[idx]
            picked_num = picked_nums[idx]
            self.slot_coords[idx] = (zx, zy, rx, ry, role_lbl)

            c.create_text(zx, zy - ry - 10, text=f"Z{idx + 1}", fill="#7c2d12", font=("Segoe UI", 9, "bold"))

            if picked_num and picked_num in players_map:
                p_name, p_pos = players_map[picked_num]
                matched = self._is_role_match(p_pos, role_lbl)
                halo_c = "#bbf7d0" if matched else "#fecaca"
                fill_c = "#16a34a" if matched else "#dc2626"
                short_name = p_name if len(p_name) <= 10 else p_name[:9] + "…"
                c.create_oval(zx - rx - 3, zy - ry - 3, zx + rx + 3, zy + ry + 3, fill=halo_c, outline="")
                c.create_oval(zx - rx, zy - ry, zx + rx, zy + ry, fill=fill_c, outline="#ffffff", width=2)
                c.create_text(zx, zy - 7, text=f"#{picked_num} {p_pos}", fill="#ffffff", font=("Segoe UI", 9, "bold"))
                c.create_text(zx, zy + 8, text=short_name, fill="#f0fdf4" if matched else "#fef2f2", font=("Segoe UI", 8))
            else:
                c.create_oval(zx - rx - 3, zy - ry - 3, zx + rx + 3, zy + ry + 3, fill="#e5e7eb", outline="")
                c.create_oval(zx - rx, zy - ry, zx + rx, zy + ry, fill="#9ca3af", outline="#ffffff", width=2)
                c.create_text(zx, zy, text=role_lbl, fill="#ffffff", font=("Segoe UI", 11, "bold"))

    def _on_canvas_click(self, event):
        self._close_dropdown()
        for idx, (zx, zy, rx, ry, role_lbl) in self.slot_coords.items():
            if (zx - rx <= event.x <= zx + rx) and (zy - ry <= event.y <= zy + ry):
                self._open_player_dropdown(idx, zx, zy + ry + 6, role_lbl)
                return

    def _open_player_dropdown(self, slot_idx, x_pos, y_pos, role_lbl):
        roster = self.rosters[self.active_team]
        if not roster:
            return

        already_picked = {
            num for i, num in enumerate(self.selected_by_team[self.active_team])
            if i != slot_idx and num is not None
        }

        popup = ctk.CTkFrame(
            self.court_canvas,
            fg_color="#ffffff",
            corner_radius=10,
            border_width=1,
            border_color="#d4d4d8",
        )

        def sort_key(item):
            _num, _name, pos = item
            match_role = self._is_role_match(pos, role_lbl)
            return (0 if match_role else 1, int(_num))

        for num, name, pos in sorted(roster, key=sort_key):
            num_str = str(num)
            is_used = num_str in already_picked or (pos == "L" and slot_idx in (1, 2, 3))
            txt = f"#{num_str}  {name} [{pos}]" + ("  ✓" if num_str == self.selected_by_team[self.active_team][slot_idx] else "")
            btn = ctk.CTkButton(
                popup,
                text=txt,
                height=28,
                corner_radius=6,
                anchor="w",
                font=("Segoe UI", 11),
                fg_color="#f4f4f5" if not is_used else "#e4e4e7",
                hover_color="#e11d48",
                text_color="#18181b" if not is_used else "#71717a",
                state="disabled" if is_used else "normal",
                command=lambda n=num_str, s=slot_idx: self._pick_player(s, n),
            )
            btn.pack(fill="x", padx=6, pady=2)

        popup.update_idletasks()
        pw = max(180, popup.winfo_reqwidth())
        ph = popup.winfo_reqheight()
        cw = max(200, self.court_canvas.winfo_width())
        ch = max(200, self.court_canvas.winfo_height())

        clamped_x = max(8, min(cw - pw - 8, int(x_pos - pw / 2)))
        clamped_y = max(8, min(ch - ph - 8, int(y_pos)))
        popup.place(x=clamped_x, y=clamped_y)
        self.active_dropdown = popup

    def _pick_player(self, slot_idx, num_str):
        if any(
            idx != slot_idx and picked == num_str
            for idx, picked in enumerate(self.selected_by_team[self.active_team])
        ):
            return
        self.selected_by_team[self.active_team][slot_idx] = num_str
        self._close_dropdown()
        self._redraw_court()

    def _on_action_click(self):
        if self.active_team == 1:
            t1_sel = [n for n in self.selected_by_team[1] if n is not None]
            if len(t1_sel) != 6:
                messagebox.showerror("Error", self.tr("err_starters_count", c1=len(t1_sel), c2=len([n for n in self.selected_by_team[2] if n is not None])))
                return
            self._close_dropdown()
            self.active_team = 2
            self.team_seg.set(f"2: {self.t2_name}")
            self.zone_seg.set(f"Z{self.setter_zone[2]}")
            self._sync_action_button()
            self._redraw_court()
        else:
            self.confirm()

    def confirm(self):
        t1_sel = [n for n in self.selected_by_team[1] if n is not None]
        t2_sel = [n for n in self.selected_by_team[2] if n is not None]
        if len(t1_sel) != 6 or len(t2_sel) != 6:
            messagebox.showerror("Error", self.tr("err_starters_count", c1=len(t1_sel), c2=len(t2_sel)))
            return
        if len(set(t1_sel)) != 6 or len(set(t2_sel)) != 6:
            messagebox.showerror("Error", self.tr("err_starter_duplicate"))
            return
        self.t1_result = t1_sel
        self.t2_result = t2_sel
        self.canceled = False
        self.destroy()


class VolleyStatsApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.lang = "RU"
        self.title(self.tr("app_title"))
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        window_w = min(1480, max(960, screen_w - 40))
        window_h = min(880, max(640, screen_h - 80))
        left = max(0, (screen_w - window_w) // 2)
        top = max(0, (screen_h - window_h) // 2)
        self.geometry(f"{window_w}x{window_h}+{left}+{top}")
        self.minsize(min(960, window_w), min(640, window_h))
        self.configure(fg_color="#f4f4f5")

        self.current_frame = None
        self.video_session = CaptureSession()
        self.video_window = None
        self.video_view_state = {}
        self.protocol("WM_DELETE_WINDOW", self._close_app)
        self.teams = {}
        self.set_history = []
        self.match_log = []
        self.current_set_num = 1
        self.selected_player_for_court = None
        self.selected_live_player = None
        self.serving_team = None
        self.undo_stack = []
        self.active_roster_team = 1
        self.selected_roster_index = 0
        self._active_view = self.show_main_menu

        self.t1_players = []
        self.t2_players = []
        self.t1_entry = None
        self.t2_entry = None

        self._build_chrome()
        self.show_main_menu()

    def open_capture_streaming(self):
        if self.video_window is None or not self.video_window.winfo_exists():
            self.video_window = CaptureWindow(self, self.video_session, self.lang)
        else:
            self.video_window.set_language(self.lang)
            self.video_window.deiconify()
            self.video_window.lift()

    def show_embedded_video(self):
        if len(self.teams) == 2:
            if self._active_view != self.show_match_workspace:
                self.show_match_workspace()
            if self.video_window is not None:
                self.video_window.withdraw()
            self.lift()
        else:
            messagebox.showinfo("Видео матча", "Начните матч или демо-матч: видео появится слева на рабочем экране.")

    def _close_app(self):
        if self.video_session.busy:
            self.video_session.stop()
            self.title("VolleyStats • Завершение записи…")
            self.after(200, self._close_app)
            return
        self.video_session.close_server()
        self.destroy()

    def _mark_video_point(self):
        score = " : ".join(str(team["score"]) for team in self.teams.values())
        self.video_session.mark_point(f"Сет {self.current_set_num} · {score}")

    def tr(self, key, **kwargs):
        text = TRANSLATIONS.get(self.lang, TRANSLATIONS["RU"]).get(key, TRANSLATIONS["RU"].get(key, key))
        return text.format(**kwargs) if kwargs else text

    def _opponent_team(self, team_name):
        return next((name for name in self.teams if name != team_name), None)

    def _is_team_match_winner(self, team_name):
        opponent = self._opponent_team(team_name)
        return bool(opponent and self.teams[team_name]["sets"] > self.teams[opponent]["sets"])

    def _push_undo_snapshot(self):
        if len(self.teams) != 2:
            return
        self.undo_stack.append({
            "teams": deepcopy(self.teams),
            "set_history": deepcopy(self.set_history),
            "match_log": list(self.match_log),
            "current_set_num": self.current_set_num,
            "serving_team": self.serving_team,
            "video_checkpoint": self.video_session.marker_checkpoint(),
        })
        if len(self.undo_stack) > 100:
            self.undo_stack.pop(0)

    def undo_last_action(self):
        if not self.undo_stack:
            messagebox.showinfo("VolleyStats", "Нет действий для отмены.")
            return
        snapshot = self.undo_stack.pop()
        self.teams = snapshot["teams"]
        self.set_history = snapshot["set_history"]
        self.match_log = snapshot["match_log"]
        self.current_set_num = snapshot["current_set_num"]
        self.serving_team = snapshot["serving_team"]
        self.video_session.restore_markers(snapshot.get("video_checkpoint"))
        self.selected_player_for_court = None
        self.show_match_workspace()

    def set_language(self, lang_code):
        if lang_code in TRANSLATIONS and lang_code != self.lang:
            self.lang = lang_code
            self.title(self.tr("app_title"))
            self._active_view()
            if self.video_window is not None and self.video_window.winfo_exists():
                self.video_window.set_language(lang_code)

    def _build_chrome(self):
        self.top_chrome = ctk.CTkFrame(self, fg_color="#111827", height=44, corner_radius=0)
        self.top_chrome.pack(fill="x")
        self.top_chrome.pack_propagate(False)

        self.tab_label = ctk.CTkLabel(self.top_chrome, text="", font=("Segoe UI", 12, "bold"), text_color="#ffffff")
        self.tab_label.pack(side="left", padx=14, pady=6)

        self.lang_menu = ctk.CTkSegmentedButton(
            self.top_chrome,
            values=list(TRANSLATIONS.keys()),
            command=self.set_language,
            fg_color="#f4f4f5",
            selected_color="#e11d48",
            selected_hover_color="#be123c",
            unselected_color="#f4f4f5",
            unselected_hover_color="#e4e4e7",
            text_color="#18181b",
            font=("Segoe UI", 10, "bold"),
            height=26,
        )
        self.lang_menu.set(self.lang)
        self.lang_menu.pack(side="right", padx=14, pady=7)
        ctk.CTkButton(self.top_chrome, text="Capture — Streaming", width=180, height=28,
                      fg_color="#be123c", hover_color="#9f1239",
                      command=self.open_capture_streaming).pack(side="right", padx=8, pady=7)

        self.shell = ctk.CTkFrame(self, fg_color="#f4f4f5", corner_radius=0)
        self.shell.pack(fill="both", expand=True)

        self.sidebar = ctk.CTkFrame(self.shell, fg_color="#ffffff", width=68, corner_radius=0, border_width=1, border_color="#e5e7eb")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        nav_items = [
            ("🏠", self.show_main_menu),
            ("➕", self.show_match_creation),
            ("⚡", self.start_test_summary_mode),
            ("📂", self.import_match),
            ("💾", self.export_match),
        ]
        for icon, cmd in nav_items:
            ctk.CTkButton(self.sidebar, text=icon, font=("Segoe UI", 16), fg_color="transparent",
                          text_color="#71717a", hover_color="#f4f4f5", width=48, height=48, corner_radius=10, command=cmd).pack(padx=8, pady=4)

        ball_frame = ctk.CTkFrame(self.sidebar, fg_color="#e4e4e7", width=42, height=42, corner_radius=21)
        ball_frame.pack(side="bottom", pady=16)
        ball_frame.pack_propagate(False)
        ctk.CTkLabel(ball_frame, text="🏐", font=("Segoe UI", 18)).pack(expand=True)

        self.container = ctk.CTkFrame(self.shell, fg_color="#f4f4f5", corner_radius=0)
        self.container.pack(side="left", fill="both", expand=True)

    def _prepare_view(self, title_text, view_fn):
        self._active_view = view_fn
        self.lang_menu.set(self.lang)
        self.tab_label.configure(text=f"  🏐 VolleyStats  •  {title_text}  ")
        if self.current_frame:
            self.current_frame.destroy()
        self.current_frame = ctk.CTkFrame(self.container, fg_color="#f4f4f5")
        frame = self.current_frame
        frame.place(x=18, y=0, relwidth=1, relheight=1)

        def slide_in(offset):
            if not frame.winfo_exists():
                return
            frame.place_configure(x=offset)
            if offset > 0:
                self.after(14, lambda: slide_in(max(0, offset - 6)))

        slide_in(18)
        return self.current_frame

    def show_main_menu(self):
        frame = self._prepare_view(self.tr("tab_menu"), self.show_main_menu)

        bg_canvas = ctk.CTkCanvas(frame, bg="#f4f4f5", highlightthickness=0)
        bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        bg_canvas.create_oval(220, 80, 720, 580, fill="#ffe4e6", outline="")
        bg_canvas.create_rectangle(680, 180, 1260, 680, fill="#fbcfe8", outline="")

        card = ctk.CTkFrame(frame, fg_color="#ffffff", width=460, height=450, corner_radius=20, border_width=1, border_color="#e4e4e7")
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        badge = ctk.CTkFrame(card, fg_color="#e0f2fe", width=64, height=64, corner_radius=32)
        badge.pack(pady=(24, 10))
        badge.pack_propagate(False)
        ctk.CTkLabel(badge, text="🏐", font=("Segoe UI", 28)).pack(expand=True)

        ctk.CTkLabel(card, text=self.tr("menu_title"), font=("Segoe UI", 16, "bold"), text_color="#18181b").pack(pady=(0, 2))
        ctk.CTkLabel(card, text=self.tr("menu_sub"), font=("Segoe UI", 11), text_color="#71717a").pack(pady=(0, 16))

        menu_items = [
            ("▶  ", "btn_new_match", self.show_match_creation, "#e11d48", "#be123c", "#ffffff"),
            ("▶  ", "btn_demo", self.start_demo_match, "#f4f4f5", "#e4e4e7", "#18181b"),
            ("⚡ ", "btn_test_summary", self.start_test_summary_mode, "#f4f4f5", "#e4e4e7", "#18181b"),
            ("📂 ", "btn_import", self.import_match, "#f4f4f5", "#e4e4e7", "#18181b"),
        ]
        for icon, key, cmd, bg, hov, fg in menu_items:
            ctk.CTkButton(card, text=f"{icon}{self.tr(key)}", width=340, height=40, corner_radius=8,
                          font=("Segoe UI", 12, "bold"), fg_color=bg, hover_color=hov, text_color=fg, command=cmd).pack(pady=5)

    def start_test_summary_mode(self):
        t1_sets, t2_sets = 3, random.randint(0, 2)
        if random.choice([True, False]):
            t1_sets, t2_sets = t2_sets, t1_sets

        t1, t2 = self.tr("def_t1"), self.tr("def_t2")
        self.teams = {
            t1: {
                "score": 0, "sets": t1_sets, "color": "#e11d48",
                "rotation": ["5", "11", "1", "12", "2", "3"],
                "players": {
                    "1": {"name": "Player 1", "pos": "OH", "stats": generate_random_stats("OH")},
                    "2": {"name": "Player 2", "pos": "L", "stats": generate_random_stats("L")},
                    "3": {"name": "Player 3", "pos": "S", "stats": generate_random_stats("S")},
                    "5": {"name": "Player 5", "pos": "OP", "stats": generate_random_stats("OP")},
                    "11": {"name": "Player 11", "pos": "OH", "stats": generate_random_stats("OH")},
                    "12": {"name": "Player 12", "pos": "MB", "stats": generate_random_stats("MB")},
                },
            },
            t2: {
                "score": 0, "sets": t2_sets, "color": "#2563eb",
                "rotation": ["9", "6", "14", "7", "4", "3"],
                "players": {
                    "1": {"name": "Player B1", "pos": "S", "stats": generate_random_stats("S")},
                    "3": {"name": "Player B3", "pos": "L", "stats": generate_random_stats("L")},
                    "4": {"name": "Player B4", "pos": "MB", "stats": generate_random_stats("MB")},
                    "6": {"name": "Player B6", "pos": "OP", "stats": generate_random_stats("OP")},
                    "7": {"name": "Player B7", "pos": "MB", "stats": generate_random_stats("MB")},
                    "9": {"name": "Player B9", "pos": "S", "stats": generate_random_stats("S")},
                    "14": {"name": "Player B14", "pos": "OH", "stats": generate_random_stats("OH")},
                },
            },
        }
        self.set_history = [
            (s, 25, random.randint(16, 23)) if random.choice([True, False]) else (s, random.randint(16, 23), 25)
            for s in range(1, t1_sets + t2_sets + 1)
        ]
        self.undo_stack = []
        self.match_log = [f"[{datetime.now().strftime('%H:%M:%S')}] {self.tr('test_log')}"]
        self.show_match_summary()

    def show_match_creation(self, imported_data=None, preserve_state=False):
        previous_t1_name = self.t1_entry.get().strip() if preserve_state and self.t1_entry is not None and self.t1_entry.winfo_exists() else ""
        previous_t2_name = self.t2_entry.get().strip() if preserve_state and self.t2_entry is not None and self.t2_entry.winfo_exists() else ""
        frame = self._prepare_view(self.tr("tab_rosters"), lambda: self.show_match_creation(preserve_state=True))
        wrap = ctk.CTkFrame(frame, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=16, pady=12)

        if imported_data is not None:
            if len(imported_data) != 2:
                raise ValueError("В JSON должно быть ровно две команды.")
            t1_name, t2_name = list(imported_data.keys())[:2]
            self.t1_players = [(int(num), info["name"], info["pos"]) for num, info in imported_data[t1_name]["players"].items()]
            self.t2_players = [(int(num), info["name"], info["pos"]) for num, info in imported_data[t2_name]["players"].items()]
            if len({item[0] for item in self.t1_players}) != len(self.t1_players) or len({item[0] for item in self.t2_players}) != len(self.t2_players):
                raise ValueError("В одной команде обнаружены повторяющиеся номера игроков.")
        elif preserve_state and self.t1_players and self.t2_players:
            t1_name = previous_t1_name or self.tr("def_t1")
            t2_name = previous_t2_name or self.tr("def_t2")
        else:
            t1_name, t2_name = self.tr("def_t1"), self.tr("def_t2")
            self.t1_players = list(zip([1, 2, 3, 4, 6, 7, 9], self.tr("def_p1"), ["S", "OH", "OP", "MB", "MB", "L", "OH"]))
            self.t2_players = list(zip([1, 3, 5, 6, 7, 9, 10], self.tr("def_p2"), ["MB", "OH", "MB", "OH", "L", "OP", "S"]))

        top_hdr = ctk.CTkFrame(wrap, fg_color="#ffffff", corner_radius=12, height=48)
        top_hdr.pack(fill="x", pady=(0, 10))
        top_hdr.pack_propagate(False)

        self.roster_hdr_lbl = ctk.CTkLabel(top_hdr, text=self.tr("rosters_title"), font=("Segoe UI", 14, "bold"), text_color="#18181b")
        self.roster_hdr_lbl.pack(side="left", padx=16)

        team_switch = ctk.CTkSegmentedButton(
            top_hdr,
            values=["1", "2"],
            command=self._on_switch_roster_team,
            fg_color="#f4f4f5",
            selected_color="#e11d48",
            selected_hover_color="#be123c",
            unselected_color="#f4f4f5",
            text_color="#18181b",
            font=("Segoe UI", 11, "bold"),
        )
        team_switch.set(str(self.active_roster_team))
        team_switch.pack(side="right", padx=14, pady=8)

        names_bar = ctk.CTkFrame(wrap, fg_color="#ffffff", corner_radius=12)
        names_bar.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(names_bar, text=self.tr("lbl_team1"), font=("Segoe UI", 10, "bold"), text_color="#71717a").pack(side="left", padx=(14, 6), pady=9)
        self.t1_entry = ctk.CTkEntry(names_bar, height=32, width=300, fg_color="#f4f4f5", text_color="#18181b", border_color="#e4e4e7")
        self.t1_entry.insert(0, t1_name)
        self.t1_entry.pack(side="left", padx=(0, 18), pady=7)
        ctk.CTkLabel(names_bar, text=self.tr("lbl_team2"), font=("Segoe UI", 10, "bold"), text_color="#71717a").pack(side="left", padx=(0, 6), pady=9)
        self.t2_entry = ctk.CTkEntry(names_bar, height=32, width=300, fg_color="#f4f4f5", text_color="#18181b", border_color="#e4e4e7")
        self.t2_entry.insert(0, t2_name)
        self.t2_entry.pack(side="left", padx=(0, 14), pady=7)

        body = ctk.CTkFrame(wrap, fg_color="transparent")
        body.pack(fill="both", expand=True)

        left_card = ctk.CTkFrame(body, fg_color="#ffffff", corner_radius=14)
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.roster_tree = ttk.Treeview(left_card, columns=("num", "name", "pos"), show="headings", height=16)
        self.roster_tree.heading("num", text=self.tr("lbl_num"))
        self.roster_tree.heading("name", text=self.tr("lbl_name"))
        self.roster_tree.heading("pos", text=self.tr("lbl_pos"))
        self.roster_tree.column("num", width=70, anchor="center")
        self.roster_tree.column("name", width=260, anchor="w")
        self.roster_tree.column("pos", width=90, anchor="center")
        self.roster_tree.pack(fill="both", expand=True, padx=14, pady=14)
        self.roster_tree.bind("<<TreeviewSelect>>", self._on_roster_row_select)

        right_card = ctk.CTkFrame(body, fg_color="#ffffff", width=360, corner_radius=14)
        right_card.pack(side="right", fill="y")
        right_card.pack_propagate(False)

        ctk.CTkLabel(right_card, text=self.tr("roster_panel_title"), font=("Segoe UI", 13, "bold"), text_color="#18181b").pack(anchor="w", padx=18, pady=(14, 8))
        ctk.CTkButton(right_card, text=self.tr("btn_team_database"), height=34, corner_radius=8,
                      font=("Segoe UI", 11, "bold"), fg_color="#2563eb", hover_color="#1d4ed8", text_color="#ffffff",
                      command=self.open_roster_import).pack(fill="x", padx=18, pady=(0, 10))

        ctk.CTkLabel(right_card, text=self.tr("lbl_num"), font=("Segoe UI", 11), text_color="#71717a").pack(anchor="w", padx=18)
        self.p_num_entry = ctk.CTkEntry(right_card, height=32, fg_color="#f4f4f5", text_color="#18181b", border_color="#e4e4e7")
        self.p_num_entry.pack(fill="x", padx=18, pady=(2, 8))

        ctk.CTkLabel(right_card, text=self.tr("lbl_name"), font=("Segoe UI", 11), text_color="#71717a").pack(anchor="w", padx=18)
        self.p_name_entry = ctk.CTkEntry(right_card, height=32, fg_color="#f4f4f5", text_color="#18181b", border_color="#e4e4e7")
        self.p_name_entry.pack(fill="x", padx=18, pady=(2, 8))

        ctk.CTkLabel(right_card, text=self.tr("lbl_pos"), font=("Segoe UI", 11), text_color="#71717a").pack(anchor="w", padx=18)
        self.p_pos_var = ctk.StringVar(value="OH")
        for code, desc in [("S", "Setter (S)"), ("MB", "Middle (MB)"), ("OH", "Outside (OH)"), ("OP", "Opposite (OP)"), ("L", "Libero (L)")]:
            ctk.CTkRadioButton(right_card, text=desc, variable=self.p_pos_var, value=code, font=("Segoe UI", 11),
                             text_color="#18181b", fg_color="#e11d48", hover_color="#be123c").pack(anchor="w", padx=24, pady=2)

        ctk.CTkButton(right_card, text=self.tr("btn_add_player"), height=36, corner_radius=8,
                      font=("Segoe UI", 12, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=self._add_player_active).pack(fill="x", padx=18, pady=(12, 6))

        act_row = ctk.CTkFrame(right_card, fg_color="transparent")
        act_row.pack(fill="x", padx=18, pady=4)
        ctk.CTkButton(act_row, text=self.tr("btn_edit_player"), height=32, corner_radius=8,
                      font=("Segoe UI", 11, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=self._edit_selected_player).pack(side="left", fill="x", expand=True, padx=(0, 4))
        ctk.CTkButton(act_row, text=self.tr("btn_delete_player"), height=32, corner_radius=8,
                      font=("Segoe UI", 11, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=self._delete_selected_player).pack(side="right", fill="x", expand=True, padx=(4, 0))

        ctk.CTkButton(right_card, text=self.tr("btn_select_starters"), height=36, corner_radius=8,
                      font=("Segoe UI", 12, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=self.open_starter_selection).pack(fill="x", padx=18, pady=(14, 6))

        ctk.CTkButton(right_card, text=self.tr("btn_back_menu"), height=34, corner_radius=8,
                      font=("Segoe UI", 11, "bold"), fg_color="#f4f4f5", hover_color="#e4e4e7", text_color="#18181b",
                      command=self.show_main_menu).pack(fill="x", padx=18, pady=(0, 12))

        self.refresh_rosters_ui()

    def open_roster_import(self):
        path = filedialog.askopenfilename(
            parent=self,
            title=self.tr("team_db_title"),
            filetypes=[("VolleyStation / DataVolley", ("*.vsm", "*.dvw")),
                       ("VolleyStation match (*.vsm)", "*.vsm"),
                       ("DataVolley match (*.dvw)", "*.dvw"),
                       ("All files", "*.*")],
        )
        if not path:
            return
        try:
            if path.lower().endswith(".vsm"):
                teams = read_vsm_rosters(path)
            elif path.lower().endswith(".dvw"):
                project = read_dvw(path)
                teams = {
                    name: [(int(number), player["name"], player["pos"])
                           for number, player in sorted(team["players"].items(), key=lambda item: int(item[0]))]
                    for name, team in project["teams"].items()
                }
            else:
                raise ValueError("Выберите файл .vsm VolleyStation или .dvw DataVolley.")
        except (OSError, ValueError, TypeError, KeyError) as exc:
            messagebox.showerror(self.tr("btn_team_database"), str(exc), parent=self)
            return
        if not teams:
            messagebox.showerror(self.tr("btn_team_database"), self.tr("err_duplicate_number"), parent=self)
            return

        win = ctk.CTkToplevel(self)
        win.title(self.tr("team_db_title"))
        win.geometry("680x570")
        win.transient(self)
        win.grab_set()
        ctk.CTkLabel(win, text=self.tr("team_db_hint"), font=("Segoe UI", 12),
                     text_color="#52525b", wraplength=620, justify="left").pack(anchor="w", padx=18, pady=(16, 8))
        names = list(teams)
        selected_name = ctk.StringVar(value=names[0])
        picker = ctk.CTkComboBox(win, values=names, variable=selected_name, state="readonly", height=34)
        picker.pack(fill="x", padx=18, pady=(0, 10))
        tree = ttk.Treeview(win, columns=("num", "name", "pos"), show="headings", height=17)
        tree.heading("num", text=self.tr("lbl_num"))
        tree.heading("name", text=self.tr("lbl_name"))
        tree.heading("pos", text=self.tr("lbl_pos"))
        tree.column("num", width=70, anchor="center")
        tree.column("name", width=420, anchor="w")
        tree.column("pos", width=100, anchor="center")
        tree.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        def selected_team():
            name = selected_name.get()
            return name, teams.get(name, teams[names[0]])

        def refresh(*_):
            _name, roster = selected_team()
            tree.delete(*tree.get_children())
            for number, player_name, position in roster:
                tree.insert("", "end", values=(number, player_name, position))
        picker.configure(command=refresh)
        refresh()

        def import_team():
            team_name, roster = selected_team()
            if not roster or len({row[0] for row in roster}) != len(roster):
                messagebox.showerror(self.tr("btn_team_database"), self.tr("err_duplicate_number"), parent=win)
                return
            if self.active_roster_team == 1:
                self.t1_players = roster
                self.t1_entry.delete(0, "end")
                self.t1_entry.insert(0, team_name)
            else:
                self.t2_players = roster
                self.t2_entry.delete(0, "end")
                self.t2_entry.insert(0, team_name)
            self.refresh_rosters_ui()
            win.destroy()

        buttons = ctk.CTkFrame(win, fg_color="transparent")
        buttons.pack(fill="x", padx=18, pady=(0, 16))
        ctk.CTkButton(buttons, text=self.tr("team_db_import"), command=import_team).pack(fill="x", expand=True)

    def _on_switch_roster_team(self, val):
        self.active_roster_team = 1 if val.startswith("1") else 2
        self.selected_roster_index = 0
        self.refresh_rosters_ui()

    def _active_roster_list(self):
        return self.t1_players if self.active_roster_team == 1 else self.t2_players

    def _on_roster_row_select(self, _event):
        sel = self.roster_tree.selection()
        if sel:
            try:
                self.selected_roster_index = int(sel[0])
            except ValueError:
                self.selected_roster_index = 0

    def _add_player_active(self):
        try:
            num = int(self.p_num_entry.get().strip())
            name = self.p_name_entry.get().strip()
            pos = self.p_pos_var.get() or "OH"
            if name:
                roster = self._active_roster_list()
                if any(existing_num == num for existing_num, _name, _pos in roster):
                    messagebox.showerror("Error", self.tr("err_duplicate_number"))
                    return
                roster.append((num, name, pos))
                self.p_num_entry.delete(0, "end")
                self.p_name_entry.delete(0, "end")
                self.refresh_rosters_ui()
        except ValueError:
            messagebox.showerror("Error", self.tr("err_num_int"))

    def _edit_selected_player(self):
        roster = self._active_roster_list()
        selection = self.roster_tree.selection() if self.roster_tree.winfo_exists() else ()
        if not roster or not selection:
            return
        idx = int(selection[0])
        self.selected_roster_index = idx
        curr_num, curr_name, curr_pos = roster[idx]

        def save_cb(new_num, new_name, new_pos):
            if any(i != idx and item[0] == new_num for i, item in enumerate(roster)):
                messagebox.showerror("Error", self.tr("err_duplicate_number"))
                return
            roster[idx] = (new_num, new_name, new_pos)
            self.refresh_rosters_ui()

        EditPlayerDialog(self, curr_num, curr_name, curr_pos, save_cb)

    def _delete_selected_player(self):
        roster = self._active_roster_list()
        selection = self.roster_tree.selection() if self.roster_tree.winfo_exists() else ()
        if not roster or not selection:
            return
        idx = int(selection[0])
        roster.pop(idx)
        self.selected_roster_index = max(0, idx - 1)
        self.refresh_rosters_ui()

    def refresh_rosters_ui(self):
        if not hasattr(self, "roster_tree") or not self.roster_tree.winfo_exists():
            return
        t_name = self.t1_entry.get().strip() if self.active_roster_team == 1 else self.t2_entry.get().strip()
        self.roster_hdr_lbl.configure(text=f"{t_name} ({self.tr('roster_panel_title')})")
        for item in self.roster_tree.get_children():
            self.roster_tree.delete(item)
        for idx, (num, name, pos) in enumerate(self._active_roster_list()):
            self.roster_tree.insert("", "end", iid=str(idx), values=(num, name, pos))

    def open_starter_selection(self):
        t1_name = self.t1_entry.get().strip() if self.t1_entry else self.tr("def_t1")
        t2_name = self.t2_entry.get().strip() if self.t2_entry else self.tr("def_t2")
        if t1_name and t2_name and t1_name.casefold() == t2_name.casefold():
            messagebox.showerror("Error", self.tr("err_same_team_names"))
            return
        if len(self.t1_players) < 6 or len(self.t2_players) < 6:
            messagebox.showerror("Error", self.tr("err_starters_count", c1=len(self.t1_players), c2=len(self.t2_players)))
            return
        dlg = StarterSelectionDialog(self, t1_name or self.tr("def_t1"), self.t1_players, t2_name or self.tr("def_t2"), self.t2_players)
        self.wait_window(dlg)
        if not dlg.canceled:
            self.init_match_data(t1_name or self.tr("def_t1"), t2_name or self.tr("def_t2"), dlg.t1_result, dlg.t2_result)

    def init_match_data(self, t1_name, t2_name, t1_starters, t2_starters):
        if t1_name.casefold() == t2_name.casefold():
            messagebox.showerror("Error", self.tr("err_same_team_names"))
            return
        if len({num for num, _name, _pos in self.t1_players}) != len(self.t1_players) or len({num for num, _name, _pos in self.t2_players}) != len(self.t2_players):
            messagebox.showerror("Error", self.tr("err_duplicate_number"))
            return
        self.teams = {
            t1_name: {
                "score": 0, "sets": 0, "color": "#e11d48", "rotation": t1_starters[:6],
                "players": {str(num): {"name": name, "pos": pos, "stats": empty_stats()} for num, name, pos in self.t1_players},
            },
            t2_name: {
                "score": 0, "sets": 0, "color": "#2563eb", "rotation": t2_starters[:6],
                "players": {str(num): {"name": name, "pos": pos, "stats": empty_stats()} for num, name, pos in self.t2_players},
            },
        }
        self.set_history = []
        self.match_log = []
        self.undo_stack = []
        self.current_set_num = 1
        self.serving_team = t1_name
        self.selected_player_for_court = None
        self.show_match_workspace()

    def start_demo_match(self):
        t1, t2 = self.tr("def_t1"), self.tr("def_t2")
        self.teams = {
            t1: {
                "score": 0, "sets": 0, "color": "#e11d48", "rotation": ["2", "4", "3", "9", "6", "1"],
                "players": {
                    str(num): {"name": name, "pos": pos, "stats": empty_stats()}
                    for num, name, pos in zip([1, 2, 3, 4, 6, 7, 9], self.tr("def_p1"), ["S", "OH", "OP", "MB", "MB", "L", "OH"])
                },
            },
            t2: {
                "score": 0, "sets": 0, "color": "#2563eb", "rotation": ["10", "1", "9", "3", "5", "6"],
                "players": {
                    str(num): {"name": name, "pos": pos, "stats": empty_stats()}
                    for num, name, pos in zip([1, 3, 5, 6, 7, 9, 10], self.tr("def_p2"), ["MB", "OH", "MB", "OH", "L", "OP", "S"])
                },
            },
        }
        self.set_history = []
        self.undo_stack = []
        self.current_set_num = 1
        self.match_log = [f"[12:00:00] {self.tr('demo_log')}"]
        self.serving_team = t1
        self.selected_player_for_court = None
        self.show_match_workspace()

    def rotate_team(self, team_name, record_undo=True):
        rot = self.teams[team_name]["rotation"][:6]
        if len(rot) == 6:
            if record_undo:
                self._push_undo_snapshot()
            self.teams[team_name]["rotation"] = rot[1:] + rot[:1]
        self.log_message(f"Rotate: {team_name}")
        if hasattr(self, "court_canvas") and self.court_canvas.winfo_exists():
            self.draw_volleystation_court(self.t1_name, self.t2_name)

    def import_match(self):
        file_path = filedialog.askopenfilename(
            parent=self,
            filetypes=[("DataVolley scout (*.dvw)", "*.dvw"),
                       ("VolleyStation match (*.vsm)", "*.vsm"),
                       ("All files", "*.*")],
        )
        if not file_path:
            return
        try:
            if file_path.lower().endswith(".dvw"):
                self._restore_match_project(read_dvw(file_path))
                return
            if file_path.lower().endswith(".vsm"):
                self._restore_match_project(read_vsm(file_path))
                return
            raise ValueError("Выберите матч в формате DataVolley .dvw или VolleyStation .vsm.")
        except Exception as e:
            messagebox.showerror(self.tr("app_title"), str(e), parent=self)

    def _restore_match_project(self, data):
        raw_teams = data.get("teams", {})
        if len(raw_teams) != 2:
            raise ValueError("В сохранённом матче должно быть ровно две команды.")

        restored = {}
        for team_name, team_data in raw_teams.items():
            team_name = str(team_name).strip()
            if not team_name or any(existing.casefold() == team_name.casefold() for existing in restored):
                raise ValueError("В сохранённом матче должны быть две команды с разными названиями.")
            if not isinstance(team_data, dict) or not isinstance(team_data.get("players"), dict):
                raise ValueError(f"Некорректные данные команды: {team_name}")
            players = {}
            for raw_num, player in team_data["players"].items():
                try:
                    num = str(int(raw_num))
                except (TypeError, ValueError):
                    raise ValueError(f"Некорректный номер игрока: {raw_num}")
                if int(num) < 0:
                    raise ValueError(f"Некорректный номер игрока: {raw_num}")
                if num in players:
                    raise ValueError(f"Повторяется номер игрока #{num} в команде {team_name}.")
                if not isinstance(player, dict):
                    raise ValueError(f"Некорректные данные игрока #{num}.")
                stats = empty_stats()
                raw_stats = player.get("stats", {})
                if not isinstance(raw_stats, dict):
                    raise ValueError(f"Некорректная статистика игрока #{num}.")
                for stat_name in stats:
                    try:
                        stats[stat_name] = max(0, int(raw_stats.get(stat_name, 0)))
                    except (TypeError, ValueError):
                        raise ValueError(f"Некорректное значение статистики {stat_name} у игрока #{num}.")
                players[num] = {
                    "name": str(player.get("name", f"Player {num}")),
                    "pos": str(player.get("pos", "OH")),
                    "stats": stats,
                }
            try:
                rotation = [str(int(num)) for num in team_data.get("rotation", [])]
            except (TypeError, ValueError):
                raise ValueError(f"Некорректные номера в расстановке команды {team_name}.")
            if len(rotation) != 6 or len(set(rotation)) != 6 or any(num not in players for num in rotation):
                raise ValueError(f"Некорректная расстановка команды {team_name}.")
            restored[str(team_name)] = {
                "score": max(0, int(team_data.get("score", 0))),
                "sets": max(0, int(team_data.get("sets", 0))),
                "color": str(team_data.get("color", "#e11d48")),
                "rotation": rotation,
                "players": players,
            }

        self.teams = restored
        self.set_history = [tuple(item) for item in data.get("set_history", []) if isinstance(item, (list, tuple)) and len(item) == 3]
        self.match_log = [str(item) for item in data.get("match_log", [])]
        self.current_set_num = max(1, int(data.get("current_set_num", 1)))
        self.serving_team = data.get("serving_team")
        if self.serving_team not in self.teams:
            self.serving_team = next(iter(self.teams))
        self.selected_player_for_court = None
        self.undo_stack = []
        self.show_match_workspace()

    def export_match(self):
        if not self.teams:
            return
        file_path = filedialog.asksaveasfilename(
            parent=self,
            defaultextension=".dvw",
            filetypes=[("DataVolley scout (*.dvw)", "*.dvw")],
        )
        if not file_path:
            return
        try:
            project_data = {
                "format": "volley-stats-match-v2",
                "teams": self.teams,
                "set_history": self.set_history,
                "match_log": self.match_log,
                "current_set_num": self.current_set_num,
                "serving_team": self.serving_team,
            }
            write_dvw(project_data, file_path)
            self.log_message(f"DataVolley .dvw saved: {file_path}")
        except Exception as e:
            messagebox.showerror(self.tr("app_title"), str(e), parent=self)

    def show_match_workspace(self):
        team_names = list(self.teams.keys())
        self.t1_name, self.t2_name = team_names[0], team_names[1]
        t1_data, t2_data = self.teams[self.t1_name], self.teams[self.t2_name]

        frame = self._prepare_view(
            f"{self.t1_name} {t1_data['sets']}:{t2_data['sets']} {self.t2_name}",
            self.show_match_workspace,
        )
        ws = ctk.CTkFrame(frame, fg_color="transparent")
        ws.pack(fill="both", expand=True, padx=10, pady=10)

        # Adjustable work areas: video and roster left, scouting and timeline right.
        self.workspace_split = tk.PanedWindow(ws, orient="horizontal", bg="#e2e8f0", bd=0,
                                              sashwidth=8, sashrelief="flat", opaqueresize=True)
        self.workspace_split.pack(fill="both", expand=True)
        video_column = tk.PanedWindow(self.workspace_split, orient="vertical", bg="#e2e8f0", bd=0,
                                      sashwidth=7, opaqueresize=True)
        scout_column = tk.PanedWindow(self.workspace_split, orient="vertical", bg="#e2e8f0", bd=0,
                                      sashwidth=7, opaqueresize=True)
        self.scout_split = scout_column
        self.workspace_split.add(video_column, minsize=340, stretch="always", width=max(350, int(self.winfo_width() * .4)))
        self.workspace_split.add(scout_column, minsize=460, stretch="always")
        self.embedded_video = EmbeddedVideoPanel(video_column, self.video_session, self.open_capture_streaming, self.video_view_state)
        video_column.add(self.embedded_video, minsize=280, height=max(300, int(self.winfo_height() * .46)), stretch="always")
        col_right = ctk.CTkFrame(video_column, fg_color="transparent")
        video_column.add(col_right, minsize=140, stretch="always")
        col_mid = ctk.CTkFrame(scout_column, fg_color="transparent")
        scout_column.add(col_mid, minsize=350, stretch="always")
        col_left = ctk.CTkFrame(scout_column, fg_color="#ffffff", corner_radius=14)
        scout_column.add(col_left, minsize=115, height=200, stretch="never")

        ctk.CTkLabel(col_left, text=self.tr("codes_title"), font=("Segoe UI", 12, "bold"), text_color="#18181b").pack(anchor="w", padx=12, pady=(12, 6))
        self.log_box = ctk.CTkTextbox(col_left, height=50, fg_color="#f9f9fb", text_color="#18181b", font=("Consolas", 11), corner_radius=8)
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        for item in self.match_log:
            self.log_box.insert("end", item + "\n")
        self.log_box.configure(state="disabled")

        input_box = ctk.CTkFrame(col_left, fg_color="#f9f9fb", corner_radius=10)
        input_box.pack(side="bottom", fill="x", padx=12, pady=(0, 10))
        ctk.CTkLabel(input_box, text=self.tr("input_hint"), font=("Segoe UI", 10), text_color="#71717a").pack(anchor="w", padx=8, pady=(6, 2))
        row_in = ctk.CTkFrame(input_box, fg_color="transparent")
        row_in.pack(fill="x", padx=8, pady=(0, 8))
        self.cmd_entry = ctk.CTkEntry(row_in, font=("Consolas", 12, "bold"), height=32, fg_color="#ffffff", text_color="#18181b", border_color="#e4e4e7")
        self.cmd_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.cmd_entry.bind("<Return>", lambda e: self.process_datavolley_command())
        ctk.CTkButton(row_in, text="?", width=28, height=32,
                      command=lambda: messagebox.showinfo(self.tr("cheatsheet_title"), self.tr("cheatsheet_text"))).pack(side="right", padx=(4, 0))
        ctk.CTkButton(row_in, text=self.tr("btn_pts"), width=48, height=32, font=("Segoe UI", 11, "bold"),
                      fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff", command=self.process_datavolley_command).pack(side="right")

        court_card = ctk.CTkFrame(col_mid, fg_color="#ffffff", corner_radius=14)
        court_card.pack(side="top", fill="both", expand=True)

        hdr_mid = ctk.CTkFrame(court_card, fg_color="transparent")
        hdr_mid.pack(fill="x", padx=10, pady=(8, 2))
        ctk.CTkLabel(hdr_mid, text=f"{self.t1_name} vs {self.t2_name}",
                      font=("Segoe UI", 13, "bold"), text_color="#18181b").pack(side="left")
        self.court_status_lbl = ctk.CTkLabel(court_card, text=self.tr("court_status_default"),
                                             font=("Segoe UI", 10, "bold"), text_color="#71717a")
        self.court_status_lbl.pack_forget()
        ctk.CTkButton(
            hdr_mid, text=self.tr("btn_manual_action"), height=28, corner_radius=8,
            font=("Segoe UI", 10, "bold"), fg_color="#0f766e", hover_color="#115e59",
            text_color="#ffffff", command=self.open_manual_entry,
        ).pack(side="right", padx=(0, 10))
        self.court_status_lbl.pack(in_=court_card, fill="x", padx=10, pady=0)

        score_bar = ctk.CTkFrame(court_card, fg_color="transparent")
        score_bar.pack(fill="x", padx=14, pady=2)
        self.score_lbl1 = ctk.CTkLabel(score_bar, text=str(t1_data["score"]), font=("Segoe UI", 22, "bold"), text_color="#e11d48")
        self.score_lbl1.pack(side="left", padx=(18, 4))
        ctk.CTkButton(score_bar, text="+1", width=38, height=28, corner_radius=7,
                      font=("Segoe UI", 10, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=lambda: self.quick_point(self.t1_name)).pack(side="left", padx=(0, 5))
        ctk.CTkLabel(score_bar, text="-", font=("Segoe UI", 20, "bold"), text_color="#71717a").pack(side="left")
        self.score_lbl2 = ctk.CTkLabel(score_bar, text=str(t2_data["score"]), font=("Segoe UI", 22, "bold"), text_color="#2563eb")
        self.score_lbl2.pack(side="left", padx=(5, 4))
        ctk.CTkButton(score_bar, text="+1", width=38, height=28, corner_radius=7,
                      font=("Segoe UI", 10, "bold"), fg_color="#2563eb", hover_color="#1d4ed8", text_color="#ffffff",
                      command=lambda: self.quick_point(self.t2_name)).pack(side="left", padx=(0, 14))

        self.sets_lbl1 = ctk.CTkLabel(score_bar, text=str(t1_data["sets"]), font=("Segoe UI", 13, "bold"), text_color="#e11d48")
        self.sets_lbl1.pack(side="left", padx=2)
        ctk.CTkLabel(score_bar, text=":", font=("Segoe UI", 13, "bold"), text_color="#71717a").pack(side="left")
        self.sets_lbl2 = ctk.CTkLabel(score_bar, text=str(t2_data["sets"]), font=("Segoe UI", 13, "bold"), text_color="#2563eb")
        self.sets_lbl2.pack(side="left", padx=2)

        ctk.CTkButton(score_bar, text=self.tr("btn_rotate1"), width=86, height=28, corner_radius=6,
                      font=("Segoe UI", 10, "bold"), fg_color="#f4f4f5", hover_color="#e4e4e7", text_color="#18181b",
                      command=lambda: self.rotate_team(self.t1_name)).pack(side="right")

        court_holder = ctk.CTkFrame(court_card, fg_color="transparent", height=120)
        court_holder.pack(fill="both", expand=True, padx=10, pady=4)
        court_holder.pack_propagate(False)

        self.court_canvas = ctk.CTkCanvas(court_holder, bg="#ffffff", highlightthickness=0)
        self.court_canvas.pack(fill="both", expand=True)
        self.court_canvas.bind("<Configure>", lambda e: self.draw_volleystation_court(self.t1_name, self.t2_name))
        self.court_canvas.bind("<Button-1>", self.on_court_click)

        self.quick_action_panel = ctk.CTkFrame(
            court_card, fg_color="#f8fafc", corner_radius=12,
            border_width=1, border_color="#e2e8f0",
        )
        self.quick_action_header = ctk.CTkFrame(self.quick_action_panel, fg_color="transparent")
        self.quick_action_header.pack(fill="x", padx=10, pady=(8, 4))
        self.quick_action_player_lbl = ctk.CTkLabel(
            self.quick_action_header, text="", font=("Segoe UI", 12, "bold"), text_color="#111827"
        )
        self.quick_action_player_lbl.pack(side="left")
        ctk.CTkButton(
            self.quick_action_header, text="×", width=28, height=26, corner_radius=7,
            fg_color="transparent", hover_color="#e2e8f0", text_color="#64748b",
            command=self.hide_quick_action_panel,
        ).pack(side="right")
        self.manual_entry_row = ctk.CTkFrame(self.quick_action_panel, fg_color="transparent")
        self.manual_team_var = ctk.StringVar(value=self.t1_name)
        self.manual_player_var = ctk.StringVar(value="")
        self.manual_team_menu = ctk.CTkOptionMenu(
            self.manual_entry_row, variable=self.manual_team_var, values=[self.t1_name, self.t2_name],
            command=self._refresh_manual_players, height=30, corner_radius=8,
            fg_color="#ffffff", button_color="#e2e8f0", button_hover_color="#cbd5e1",
            text_color="#0f172a", dropdown_fg_color="#ffffff", dropdown_text_color="#0f172a",
        )
        self.manual_team_menu.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.manual_player_menu = ctk.CTkOptionMenu(
            self.manual_entry_row, variable=self.manual_player_var, values=["—"],
            height=30, corner_radius=8, fg_color="#ffffff", button_color="#e2e8f0",
            button_hover_color="#cbd5e1", text_color="#0f172a",
            dropdown_fg_color="#ffffff", dropdown_text_color="#0f172a",
        )
        self.manual_player_menu.pack(side="left", fill="x", expand=True, padx=(4, 0))
        self.manual_player_lookup = {}
        self.manual_entry_mode = False
        self._refresh_manual_players()
        self.quick_category_row = ctk.CTkFrame(self.quick_action_panel, fg_color="transparent")
        self.quick_category_row.pack(fill="x", padx=8, pady=(0, 5))
        self.quick_outcome_row = ctk.CTkFrame(self.quick_action_panel, fg_color="transparent")
        self.quick_outcome_row.pack(fill="x", padx=8, pady=(0, 8))
        self.quick_action_panel.pack_forget()
        self.quick_action_categories = {
            "RU": [("Атака", "A"), ("Блок", "B"), ("Подача", "S"), ("Приём", "R"), ("Передача", "P")],
            "EN": [("Attack", "A"), ("Block", "B"), ("Serve", "S"), ("Reception", "R"), ("Set", "P")],
            "TR": [("Hücum", "A"), ("Blok", "B"), ("Servis", "S"), ("Manşet", "R"), ("Pas", "P")],
        }.get(self.lang, [])
        self.quick_action_skill = "A"

        bot_btns = ctk.CTkFrame(court_card, fg_color="transparent")
        self.bot_btns = bot_btns
        bot_btns.pack(fill="x", padx=14, pady=(2, 12))
        ctk.CTkButton(bot_btns, text=self.tr("btn_undo"), height=32, corner_radius=8,
                      font=("Segoe UI", 10, "bold"), fg_color="#f4f4f5", hover_color="#e4e4e7", text_color="#18181b",
                      command=self.undo_last_action).pack(side="left", fill="x", expand=True, padx=(0, 4))
        ctk.CTkButton(bot_btns, text=self.tr("btn_match_summary"), height=32, corner_radius=8,
                      font=("Segoe UI", 10, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=self.finish_and_show_summary).pack(side="left", fill="x", expand=True, padx=4)
        ctk.CTkButton(bot_btns, text=self.tr("btn_new_match_short"), height=32, corner_radius=8,
                      font=("Segoe UI", 10, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=self.show_match_creation).pack(side="right", fill="x", expand=True, padx=(4, 0))

        tbl_card = ctk.CTkFrame(col_right, fg_color="#ffffff", corner_radius=14)
        tbl_card.pack(side="top", fill="both", expand=True)
        stats_toolbar = ctk.CTkFrame(tbl_card, fg_color="transparent")
        stats_toolbar.pack(fill="x", padx=12, pady=(8, 5))
        ctk.CTkLabel(stats_toolbar, text=self.tr("live_stats_title"), font=("Segoe UI", 12, "bold"), text_color="#111827").pack(side="left", padx=2)
        columns = ("team", "num", "name", "pos", "att", "att_k", "blk", "srv", "rtg")
        table_holder = ctk.CTkFrame(tbl_card, fg_color="transparent")
        table_holder.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.tree = ttk.Treeview(table_holder, columns=columns, show="headings", height=8)
        headers = {
            "team": self.tr("col_team"), "num": self.tr("col_num"), "name": self.tr("col_name"), "pos": self.tr("col_pos"),
            "att": self.tr("col_att"), "att_k": self.tr("col_att_k"), "blk": self.tr("col_blk_k"),
            "srv": self.tr("col_srv_ace"), "rtg": self.tr("col_rtg"),
        }
        widths = {"team": 64, "num": 32, "name": 98, "pos": 34, "att": 32, "att_k": 34, "blk": 32, "srv": 32, "rtg": 48}
        width_scale = min(1.0, max(0.82, self.winfo_width() / 1200))
        for col in columns:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=int(widths[col] * width_scale), anchor="center" if col != "name" else "w")
        table_holder.grid_columnconfigure(0, weight=1)
        table_holder.grid_rowconfigure(0, weight=1)
        self.tree.grid(in_=table_holder, row=0, column=0, sticky="nsew")
        yscroll = ttk.Scrollbar(table_holder, orient="vertical", command=self.tree.yview)
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll = ttk.Scrollbar(table_holder, orient="horizontal", command=self.tree.xview)
        xscroll.grid(row=1, column=0, sticky="ew")
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.selected_live_player = None
        self.tree.bind("<<TreeviewSelect>>", self._on_live_player_selected)

        self.refresh_stats_table()
        self.draw_volleystation_court(self.t1_name, self.t2_name)

    def quick_point(self, team_name):
        self._push_undo_snapshot()
        self.teams[team_name]["score"] += 1
        self._mark_video_point()
        self._pulse_score(team_name)
        if self.serving_team != team_name:
            self.serving_team = team_name
            self.rotate_team(team_name, record_undo=False)
        self.log_message(f"Point: {team_name}")
        if not self.check_fivb_set_rules(team_name):
            self.refresh_stats_table()

    def _pulse_score(self, team_name):
        label = self.score_lbl1 if team_name == self.t1_name else self.score_lbl2
        base_color = "#e11d48" if team_name == self.t1_name else "#2563eb"
        if not label.winfo_exists():
            return
        label.configure(text_color="#f59e0b")
        self.after(220, lambda: label.configure(text_color=base_color) if label.winfo_exists() else None)

    def draw_volleystation_court(self, t1_name, t2_name):
        if not hasattr(self, "court_canvas") or not self.court_canvas.winfo_exists():
            return
        w = max(240, self.court_canvas.winfo_width())
        h = max(140, self.court_canvas.winfo_height())
        self.t1_zone_coords, self.t2_zone_coords = draw_court_diagram(
            self.court_canvas, 6, 4, w - 6, h - 4,
            self.teams[t1_name]["rotation"], self.teams[t2_name]["rotation"],
            self.teams[t1_name]["players"], self.teams[t2_name]["players"],
            t1_won=self._is_team_match_winner(t1_name),
            t2_won=self._is_team_match_winner(t2_name),
            t1_name=t1_name, t2_name=t2_name,
            selected=self.selected_player_for_court, compact=False, horizontal=True,
        )

    def _find_hit_zone(self, x_click, y_click, coords, rx=26, ry=23):
        for z_idx, (x, y, num) in coords.items():
            if (x - rx <= x_click <= x + rx) and (y - ry <= y_click <= y + ry):
                return z_idx, num
        return None, None

    def on_court_click(self, event):
        t1_z, t1_n = self._find_hit_zone(event.x, event.y, self.t1_zone_coords)
        t2_z, t2_n = self._find_hit_zone(event.x, event.y, self.t2_zone_coords)
        clicked_team, clicked_num = (self.t1_name, t1_n) if t1_z is not None else ((self.t2_name, t2_n) if t2_z is not None else (None, None))

        if clicked_team is not None:
            self.show_player_action_panel(clicked_team, clicked_num)
            return

        self.hide_quick_action_panel()

    def log_message(self, message):
        self.match_log.insert(0, f"[{datetime.now().strftime('%H:%M')}] {message}")
        if hasattr(self, "log_box") and self.log_box.winfo_exists():
            self.log_box.configure(state="normal")
            self.log_box.delete("0.0", "end")
            for item in self.match_log:
                self.log_box.insert("end", item + "\n")
            self.log_box.configure(state="disabled")

    def _quick_action_outcomes(self, skill):
        outcomes = {
            "RU": {
                "A": [("Забил · +1", "#"), ("Ошибка", "="), ("Мяч остался в игре", "")],
                "B": [("Блок-очко · +1", "#"), ("Ошибка", "=")],
                "S": [("Эйс · +1", "#"), ("Ошибка", "="), ("Мяч в игре", "")],
                "R": [("Отличный приём", "#"), ("Хороший приём", "+"), ("Ошибка приёма", "=")],
                "P": [("Точная передача", "#"), ("Неточная передача", "=")],
            },
            "EN": {
                "A": [("Kill · +1", "#"), ("Error", "="), ("Ball in play", "")],
                "B": [("Block point · +1", "#"), ("Error", "=")],
                "S": [("Ace · +1", "#"), ("Error", "="), ("Ball in play", "")],
                "R": [("Perfect reception", "#"), ("Good reception", "+"), ("Reception error", "=")],
                "P": [("Good set", "#"), ("Bad set", "=")],
            },
            "TR": {
                "A": [("Sayı · +1", "#"), ("Hata", "="), ("Top oyunda", "")],
                "B": [("Blok sayısı · +1", "#"), ("Hata", "=")],
                "S": [("Ace · +1", "#"), ("Hata", "="), ("Top oyunda", "")],
                "R": [("Mükemmel manşet", "#"), ("İyi manşet", "+"), ("Manşet hatası", "=")],
                "P": [("İyi pas", "#"), ("Hatalı pas", "=")],
            },
        }
        return outcomes.get(self.lang, outcomes["RU"])[skill]

    def show_player_action_panel(self, team_name, player_num):
        player_num = str(player_num)
        player = self.teams.get(team_name, {}).get("players", {}).get(player_num)
        if not player or not hasattr(self, "quick_action_panel"):
            return
        self.manual_entry_mode = False
        self.manual_entry_row.pack_forget()
        self.selected_live_player = (team_name, player_num)
        self.selected_player_for_court = (team_name, player_num)
        self.quick_action_player_lbl.configure(text=f"#{player_num} · {player['name']}   /   {team_name}")
        self.court_status_lbl.configure(text=self.tr("court_status_selected", num=player_num, name=player["name"]), text_color="#e11d48")
        if not self.quick_action_panel.winfo_manager():
            self.quick_action_panel.pack(fill="x", padx=14, pady=(0, 6), before=self.bot_btns)
        self.set_quick_action_category("A")
        self.draw_volleystation_court(self.t1_name, self.t2_name)

    def _refresh_manual_players(self, _value=None):
        team_name = self.manual_team_var.get()
        players = self.teams.get(team_name, {}).get("players", {})
        self.manual_player_lookup = {
            f"#{num} · {player['name']}": str(num)
            for num, player in players.items()
        }
        options = list(self.manual_player_lookup)
        self.manual_player_menu.configure(values=options or ["—"])
        if self.manual_player_var.get() not in self.manual_player_lookup:
            self.manual_player_var.set(options[0] if options else "—")

    def open_manual_entry(self):
        if not hasattr(self, "quick_action_panel"):
            return
        self.manual_entry_mode = True
        self.selected_live_player = None
        self.selected_player_for_court = None
        self.quick_action_player_lbl.configure(text=self.tr("manual_pick_player"))
        if not self.quick_action_panel.winfo_manager():
            self.quick_action_panel.pack(fill="x", padx=14, pady=(0, 6), before=self.bot_btns)
        self.manual_entry_row.pack(fill="x", padx=8, pady=(0, 5), before=self.quick_category_row)
        self.set_quick_action_category("A")
        self.court_status_lbl.configure(text=self.tr("manual_status"), text_color="#0f766e")

    def set_quick_action_category(self, skill):
        self.quick_action_skill = skill
        for widget in self.quick_category_row.winfo_children():
            widget.destroy()
        for label, category_skill in self.quick_action_categories:
            active = category_skill == skill
            ctk.CTkButton(
                self.quick_category_row, text=label, width=60, height=30, corner_radius=8,
                font=("Segoe UI", 10, "bold" if active else "normal"),
                fg_color="#e11d48" if active else "#e2e8f0",
                hover_color="#be123c" if active else "#cbd5e1",
                text_color="#ffffff" if active else "#334155",
                command=lambda s=category_skill: self.set_quick_action_category(s),
            ).pack(side="left", fill="x", expand=True, padx=2)
        for widget in self.quick_outcome_row.winfo_children():
            widget.destroy()
        colors = {"#": ("#16a34a", "#15803d"), "+": ("#2563eb", "#1d4ed8"), "=": ("#f1f5f9", "#e2e8f0"), "": ("#fef3c7", "#fde68a")}
        for label, grade in self._quick_action_outcomes(skill):
            fg, hover = colors.get(grade, ("#f1f5f9", "#e2e8f0"))
            ctk.CTkButton(
                self.quick_outcome_row, text=label, width=60, height=34, corner_radius=9,
                font=("Segoe UI", 10, "bold"), fg_color=fg, hover_color=hover,
                text_color="#ffffff" if grade in ("#", "+") else "#1e293b",
                command=lambda g=grade: self.submit_quick_action(skill, g),
            ).pack(side="left", fill="x", expand=True, padx=2)

    def hide_quick_action_panel(self):
        if hasattr(self, "quick_action_panel"):
            self.quick_action_panel.pack_forget()
        if hasattr(self, "manual_entry_row"):
            self.manual_entry_row.pack_forget()
        self.manual_entry_mode = False
        self.selected_player_for_court = None
        if hasattr(self, "court_status_lbl") and self.court_status_lbl.winfo_exists():
            self.court_status_lbl.configure(text=self.tr("court_status_default"), text_color="#71717a")
        if hasattr(self, "court_canvas") and self.court_canvas.winfo_exists():
            self.draw_volleystation_court(self.t1_name, self.t2_name)

    def submit_quick_action(self, skill, grade):
        player = self.selected_live_player
        if self.manual_entry_mode:
            player_num = self.manual_player_lookup.get(self.manual_player_var.get())
            team_name = self.manual_team_var.get()
            if not player_num or team_name not in self.teams:
                self.court_status_lbl.configure(text=self.tr("manual_select_error"), text_color="#ef4444")
                return
            player = (team_name, player_num)
        if not player:
            return
        self.hide_quick_action_panel()
        self.record_player_action(player[0], player[1], skill, grade)

    def _on_live_player_selected(self, _event=None):
        selection = self.tree.selection() if self.tree.winfo_exists() else ()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")
        if len(values) < 3:
            return
        team_name, player_num = str(values[0]), str(values[1])
        self.show_player_action_panel(team_name, player_num)

    def record_player_action(self, team_name, player_num, skill, grade):
        team = self.teams.get(team_name)
        player = team.get("players", {}).get(str(player_num)) if team else None
        if not player:
            return
        self._push_undo_snapshot()
        self._apply_single_action(str(player_num), skill, grade, (team_name, player))
        label = {"A": "Attack", "B": "Block", "S": "Serve", "R": "Reception", "P": "Pass"}.get(skill, skill)
        outcome = {"#": "positive", "=": "error", "+": "positive", "": "in play"}.get(grade, "")
        side_code = "H" if team_name == self.t1_name else "G"
        self.log_message(f"{side_code}{player_num}{skill}{grade} · {team_name} · #{player_num} {label} {outcome}".strip())
        point_team = self._action_point_team(team_name, skill, grade)
        if point_team and self._register_point(point_team):
            return
        self.draw_volleystation_court(self.t1_name, self.t2_name)
        self.refresh_stats_table()

    def refresh_stats_table(self):
        if not hasattr(self, "tree") or not self.tree.winfo_exists():
            return
        self.selected_live_player = None
        for item in self.tree.get_children():
            self.tree.delete(item)
        t1, t2 = list(self.teams.keys())[:2]
        self.score_lbl1.configure(text=str(self.teams[t1]["score"]))
        self.sets_lbl1.configure(text=str(self.teams[t1]["sets"]))
        self.score_lbl2.configure(text=str(self.teams[t2]["score"]))
        self.sets_lbl2.configure(text=str(self.teams[t2]["sets"]))

        for team_name, t_data in self.teams.items():
            is_winner = self._is_team_match_winner(team_name)
            for num, p_info in t_data["players"].items():
                s = p_info["stats"]
                rtg = calculate_player_rating(s, is_winner, p_info.get("pos", "OH"))
                self.tree.insert("", "end", values=(
                    team_name, num, p_info["name"], p_info["pos"],
                    s["att_tot"], s["att_pts"], s["blk_pts"], s["srv_pts"], f"{rtg:.1f}",
                ))

    def check_fivb_set_rules(self, scoring_team_name):
        t1, t2 = list(self.teams.keys())
        score_a, score_b = self.teams[t1]["score"], self.teams[t2]["score"]
        target_points = 15 if self.current_set_num == 5 else 25
        leader_score = self.teams[scoring_team_name]["score"]
        opponent_score = self.teams[t2 if scoring_team_name == t1 else t1]["score"]

        if leader_score >= target_points and (leader_score - opponent_score) >= 2:
            self.teams[scoring_team_name]["sets"] += 1
            self.set_history.append((self.current_set_num, score_a, score_b))
            self.log_message(self.tr("set_finished", s=self.current_set_num, a=score_a, b=score_b))
            if self.teams[scoring_team_name]["sets"] == 3:
                self.show_match_summary()
                return True
            self.current_set_num += 1
            for t_name in self.teams:
                self.teams[t_name]["score"] = 0
        return False

    def finish_and_show_summary(self):
        self._push_undo_snapshot()
        t1, t2 = list(self.teams.keys())
        if self.teams[t1]["score"] > 0 or self.teams[t2]["score"] > 0:
            self.set_history.append((self.current_set_num, self.teams[t1]["score"], self.teams[t2]["score"]))
        self.show_match_summary()

    def show_match_summary(self):
        t1, t2 = list(self.teams.keys())
        t1_data, t2_data = self.teams[t1], self.teams[t2]
        t1_won = self._is_team_match_winner(t1)

        frame = self._prepare_view(self.tr("summary_tab"), self.show_match_summary)
        root_box = ctk.CTkFrame(frame, fg_color="transparent")
        root_box.pack(fill="both", expand=True, padx=16, pady=12)

        best_key, best_info, max_rtg, max_eff = None, None, -1.0, -1.0
        sorted_players = []
        for t_name, t_data in self.teams.items():
            is_winner = self._is_team_match_winner(t_name)
            for num, p_info in t_data["players"].items():
                rtg = calculate_player_rating(p_info["stats"], is_winner, p_info.get("pos", "OH"))
                eff = get_player_efficiency(p_info["stats"])
                act_cnt = _total_actions(p_info["stats"])
                sorted_players.append((rtg, eff, act_cnt, t_name, num, p_info))
                if (
                    rtg > max_rtg
                    or (rtg == max_rtg and act_cnt > (best_info[3] if best_info else -1))
                    or (rtg == max_rtg and act_cnt == (best_info[3] if best_info else -1) and eff > max_eff)
                ):
                    max_rtg, max_eff = rtg, eff
                    best_key = (t_name, num)
                    best_info = (num, p_info["name"], t_name, act_cnt)

        ctk.CTkLabel(root_box, text=self.tr("summary_title", t1=t1, t2=t2, s1=t1_data["sets"], s2=t2_data["sets"]),
                      font=("Segoe UI", 15, "bold"), text_color="#18181b").pack(anchor="w", pady=(0, 8))

        content = ctk.CTkFrame(root_box, fg_color="transparent")
        content.pack(fill="both", expand=True)

        left_col = ctk.CTkFrame(content, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))

        mvp_card = ctk.CTkFrame(left_col, fg_color="#ffffff", corner_radius=14)
        mvp_card.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(mvp_card, text=self.tr("mvp_banner"), font=("Segoe UI", 12, "bold"), text_color="#e11d48").pack(pady=(10, 4))

        mvp_row = ctk.CTkFrame(mvp_card, fg_color="transparent")
        mvp_row.pack(pady=(0, 12))
        ctk.CTkLabel(mvp_row, text="👑", font=("Segoe UI", 22)).pack(side="left", padx=8)
        num_box = ctk.CTkFrame(mvp_row, fg_color="#e11d48", width=36, height=36, corner_radius=8)
        num_box.pack(side="left", padx=4)
        num_box.pack_propagate(False)
        ctk.CTkLabel(num_box, text=str(best_info[0] if best_info else ""), font=("Segoe UI", 13, "bold"), text_color="#ffffff").pack(expand=True)
        ctk.CTkLabel(mvp_row, text=f"{best_info[1] if best_info else ''} ({best_info[2] if best_info else ''})",
                      font=("Segoe UI", 13, "bold"), text_color="#18181b").pack(side="left", padx=8)
        rtg_badge = ctk.CTkFrame(mvp_row, fg_color="#e11d48", corner_radius=8)
        rtg_badge.pack(side="left", padx=6)
        ctk.CTkLabel(rtg_badge, text=f"{max_rtg:.1f}", font=("Segoe UI", 13, "bold"), text_color="#ffffff").pack(padx=10, pady=4)

        tbl_card = ctk.CTkFrame(left_col, fg_color="#ffffff", corner_radius=14)
        tbl_card.pack(fill="both", expand=True)

        cols = ("num", "name", "team", "pts", "rtg", "eff")
        sum_tree = ttk.Treeview(tbl_card, columns=cols, show="headings")
        col_names = {
            "num": self.tr("sum_col_num"), "name": self.tr("sum_col_name"),
            "team": self.tr("col_team"),
            "pts": self.tr("sum_col_pts"), "rtg": self.tr("sum_col_rtg"), "eff": self.tr("sum_col_eff"),
        }
        col_widths = {"num": 38, "name": 170, "team": 115, "pts": 48, "rtg": 62, "eff": 62}
        for c in cols:
            sum_tree.heading(c, text=col_names[c])
            sum_tree.column(c, width=col_widths[c], anchor="center" if c != "name" else "w")
        sum_tree.pack(fill="both", expand=True, padx=12, pady=12)

        sorted_players.sort(key=lambda x: (x[0], x[2], x[1]), reverse=True)
        for rtg, eff, _act, t_name, num, p_info in sorted_players:
            s = p_info["stats"]
            pts = s["att_pts"] + s["blk_pts"] + s["srv_pts"]
            rtg_str = f"👑 {rtg:.1f}" if best_key == (t_name, num) else f"{rtg:.1f}"
            sum_tree.insert("", "end", values=(num, p_info["name"], t_name, pts, rtg_str, f"{eff:.1f}%"))

        right_col = ctk.CTkFrame(content, fg_color="#ffffff", width=360, corner_radius=14)
        right_col.pack(side="right", fill="y")
        right_col.pack_propagate(False)

        ctk.CTkLabel(right_col, text=self.tr("field_summary_title"), font=("Segoe UI", 12, "bold"), text_color="#18181b").pack(anchor="w", padx=14, pady=(12, 4))
        sum_canvas = ctk.CTkCanvas(right_col, bg="#ffffff", highlightthickness=0)
        sum_canvas.pack(fill="both", expand=True, padx=12, pady=6)
        sum_canvas.bind(
            "<Configure>",
            lambda e: draw_court_diagram(
                sum_canvas, 4, 4, max(120, e.width - 4), max(160, e.height - 4),
                t1_data["rotation"], t2_data["rotation"], t1_data["players"], t2_data["players"],
                t1_won=t1_won, t2_won=self._is_team_match_winner(t2), mvp_key=best_key,
                t1_name=t1, t2_name=t2, compact=True, horizontal=False,
            ),
        )

        ctk.CTkButton(right_col, text=self.tr("btn_undo"), height=30, corner_radius=8,
                      font=("Segoe UI", 10, "bold"), fg_color="#f4f4f5", hover_color="#e4e4e7", text_color="#18181b",
                      command=self.undo_last_action).pack(fill="x", padx=12, pady=(4, 0))
        btn_row = ctk.CTkFrame(right_col, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(4, 12))
        ctk.CTkButton(btn_row, text=self.tr("btn_download_report"), height=34, corner_radius=8,
                      font=("Segoe UI", 9, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=self.download_match_report).pack(side="left", fill="x", expand=True, padx=(0, 3))
        ctk.CTkButton(btn_row, text="CSV", height=34, width=54, corner_radius=8,
                      font=("Segoe UI", 10, "bold"), fg_color="#2563eb", hover_color="#1d4ed8", text_color="#ffffff",
                      command=self.download_csv_report).pack(side="left", padx=3)
        ctk.CTkButton(btn_row, text=self.tr("btn_new_match_short"), height=34, corner_radius=8,
                      font=("Segoe UI", 9, "bold"), fg_color="#e11d48", hover_color="#be123c", text_color="#ffffff",
                      command=self.show_match_creation).pack(side="right", fill="x", expand=True, padx=(3, 0))

    def download_match_report(self):
        if not self.teams:
            return
        t1, t2 = list(self.teams.keys())[:2]
        t1_data, t2_data = self.teams[t1], self.teams[t2]
        t1_won = self._is_team_match_winner(t1)

        best_key, best_info, max_rtg, max_eff = None, None, -1.0, -1.0
        rows_data = []
        for t_name, t_data in self.teams.items():
            is_winner = self._is_team_match_winner(t_name)
            for num, p_info in t_data["players"].items():
                s = p_info["stats"]
                pts = s["att_pts"] + s["blk_pts"] + s["srv_pts"]
                rtg = calculate_player_rating(s, is_winner, p_info.get("pos", "OH"))
                eff = get_player_efficiency(s)
                act_cnt = _total_actions(s)
                rows_data.append((rtg, eff, act_cnt, pts, t_name, num, p_info["name"], p_info["pos"], s))
                if (
                    rtg > max_rtg
                    or (rtg == max_rtg and act_cnt > (best_info[3] if best_info else -1))
                    or (rtg == max_rtg and act_cnt == (best_info[3] if best_info else -1) and eff > max_eff)
                ):
                    max_rtg, max_eff = rtg, eff
                    best_key = (t_name, num)
                    best_info = (num, p_info["name"], t_name, act_cnt)

        rows_data.sort(key=lambda x: (x[0], x[2], x[1], x[3]), reverse=True)

        player_rows_html = []
        for rtg, eff, _act, pts, t_name, num, name, pos, s in rows_data:
            is_mvp = (t_name, num) == best_key
            mvp_badge = " 👑" if is_mvp else ""
            row_cls = ' class="mvp-row"' if is_mvp else ""
            rec_good = s.get("rec_sharp", 0) + s.get("rec_prf", 0)
            rec_str = f"{rec_good}/{s.get('rec_tot', 0)} (R#:{s.get('rec_sharp', 0)})"
            pass_str = f"{s.get('pass_prf', 0)}/{s.get('pass_tot', 0)}"
            player_rows_html.append(
                f"<tr{row_cls}>"
                f"<td>{escape(str(num))}</td>"
                f"<td><strong>{escape(str(name))}</strong>{mvp_badge}</td>"
                f"<td>{escape(str(pos))}</td>"
                f"<td>{escape(str(t_name))}</td>"
                f"<td>{pts}</td>"
                f"<td>{s['att_pts']}/{s['att_tot']}</td>"
                f"<td>{s['blk_pts']}</td>"
                f"<td>{s['srv_pts']}</td>"
                f"<td>{rec_str}</td>"
                f"<td>{pass_str}</td>"
                f"<td>{eff:.1f}%</td>"
                f"<td><strong>{rtg:.1f}</strong></td>"
                f"</tr>"
            )

        sets_html = "".join(
            f'<span class="set-pill">Сет {escape(str(s_num))}: <strong>{escape(str(a))}:{escape(str(b))}</strong></span>'
            for s_num, a, b in self.set_history
        ) or '<span class="set-pill">Сеты не зафиксированы</span>'

        log_items_html = "".join(f"<li>{escape(str(line))}</li>" for line in reversed(self.match_log)) or "<li>Лог пуст</li>"

        mvp_text = (
            f"#{best_info[0]} {best_info[1]} ({best_info[2]}) — рейтинг {max_rtg:.1f}"
            if best_info else "Нет данных"
        )
        mvp_text = escape(mvp_text)
        safe_t1, safe_t2 = escape(str(t1)), escape(str(t2))

        html_doc = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>{safe_t1} vs {safe_t2} — Итог матча</title>
<style>
  body {{
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #f4f4f5;
    color: #18181b;
    margin: 0;
    padding: 24px;
  }}
  .wrap {{
    max-width: 1120px;
    margin: 0 auto;
  }}
  .card {{
    background: #ffffff;
    border: 1px solid #e4e4e7;
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 16px;
  }}
  .header-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
  }}
  h1 {{
    margin: 0;
    font-size: 22px;
  }}
  .score-badge {{
    background: #e11d48;
    color: #ffffff;
    font-weight: 700;
    font-size: 20px;
    padding: 8px 16px;
    border-radius: 10px;
  }}
  .sets-row {{
    margin-top: 12px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .set-pill {{
    background: #f4f4f5;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 13px;
  }}
  .mvp-box {{
    background: #fff1f2;
    border: 1px solid #fecdd3;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 16px;
  }}
  .mvp-title {{
    color: #be123c;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.5px;
    margin-bottom: 4px;
  }}
  .mvp-val {{
    font-size: 16px;
    font-weight: 700;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }}
  th, td {{
    padding: 9px 10px;
    border-bottom: 1px solid #e4e4e7;
    text-align: center;
  }}
  th {{
    background: #f9f9fb;
    color: #52525b;
    font-weight: 700;
  }}
  td:nth-child(2), th:nth-child(2), td:nth-child(4), th:nth-child(4) {{
    text-align: left;
  }}
  .mvp-row {{
    background: #fff1f2;
  }}
  ul {{
    margin: 8px 0 0 0;
    padding-left: 20px;
    font-family: Consolas, monospace;
    font-size: 12px;
    color: #3f3f46;
  }}
  li {{
    margin-bottom: 4px;
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="card">
    <div class="header-top">
      <h1>{safe_t1} vs {safe_t2}</h1>
      <div class="score-badge">{t1_data['sets']} : {t2_data['sets']}</div>
    </div>
    <div class="sets-row">{sets_html}</div>
  </div>

  <div class="card">
    <div class="mvp-box">
      <div class="mvp-title">{self.tr('mvp_banner')}</div>
      <div class="mvp-val">{mvp_text}</div>
    </div>
    <table>
      <thead>
        <tr>
          <th>№</th>
          <th>Игрок</th>
          <th>Поз</th>
          <th>Команда</th>
          <th>Очки</th>
          <th>Атака (Г/В)</th>
          <th>Блок</th>
          <th>Эйсы</th>
          <th>Приём</th>
          <th>Пасы (P#/В)</th>
          <th>Эфф. %</th>
          <th>Рейтинг</th>
        </tr>
      </thead>
      <tbody>
        {''.join(player_rows_html)}
      </tbody>
    </table>
  </div>

  <div class="card">
    <strong>История действий / лог матча</strong>
    <ul>{log_items_html}</ul>
  </div>
</div>
</body>
</html>"""

        default_name = f"SUMMARY_{t1}_vs_{t2}_{datetime.now().strftime('%Y-%m-%d')}.html"
        default_name = re.sub(r'[<>:"/\\|?*]', "_", default_name.replace(" ", "_"))
        file_path = filedialog.asksaveasfilename(
            initialfile=default_name,
            defaultextension=".html",
            filetypes=[("HTML", "*.html")],
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(html_doc)
                messagebox.showinfo("OK", file_path)
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def download_csv_report(self):
        if len(self.teams) != 2:
            return
        t1, t2 = list(self.teams.keys())
        default_name = f"STATS_{t1}_vs_{t2}_{datetime.now().strftime('%Y-%m-%d')}.csv"
        default_name = re.sub(r'[<>:"/\\|?*]', "_", default_name.replace(" ", "_"))
        file_path = filedialog.asksaveasfilename(
            initialfile=default_name,
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
        )
        if not file_path:
            return

        def safe_cell(value):
            value = str(value)
            return "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value

        try:
            with open(file_path, "w", encoding="utf-8-sig", newline="") as output:
                writer = csv.writer(output)
                writer.writerow([
                    "Team", "Number", "Player", "Position", "Points",
                    "Attack kills", "Attack attempts", "Attack errors",
                    "Block points", "Block attempts", "Serve aces", "Serve attempts",
                    "Serve errors", "Reception errors", "Passes", "Rating", "Efficiency %",
                ])
                for team_name, team_data in self.teams.items():
                    winner = self._is_team_match_winner(team_name)
                    for num, player in team_data["players"].items():
                        stats = player["stats"]
                        rating = calculate_player_rating(stats, winner, player.get("pos", "OH"))
                        efficiency = get_player_efficiency(stats)
                        points = stats["att_pts"] + stats["blk_pts"] + stats["srv_pts"]
                        row = [
                            team_name, num, player["name"], player.get("pos", "OH"), points,
                            stats["att_pts"], stats["att_tot"], stats["att_err"],
                            stats["blk_pts"], stats["blk_tot"], stats["srv_pts"], stats["srv_tot"],
                            stats["srv_err"], stats["rec_err"], stats["pass_tot"],
                            f"{rating:.1f}", f"{efficiency:.1f}",
                        ]
                        writer.writerow([safe_cell(cell) for cell in row])
            messagebox.showinfo("OK", file_path)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _find_player(self, p_num, team_side=None):
        try:
            p_num = str(int(p_num))
        except (TypeError, ValueError):
            return None, None
        team_names = list(self.teams.keys())
        if team_side is not None:
            side = str(team_side).upper().rstrip(":")
            team_idx = {"H": 0, "G": 1, "1": 0, "2": 1}.get(side, -1)
            if team_idx < 0 or team_idx >= len(team_names):
                return None, None
            team_name = team_names[team_idx]
            player = self.teams[team_name]["players"].get(p_num)
            return (team_name, player) if player else (None, None)

        matches = [
            (team_name, team["players"][p_num])
            for team_name, team in self.teams.items()
            if p_num in team["players"]
        ]
        return matches[0] if len(matches) == 1 else (None, None)

    def _action_point_team(self, team_name, skill, eval_char):
        if skill in ("A", "B", "S") and eval_char == "#":
            return team_name
        if skill in ("A", "B", "S", "R") and eval_char == "=":
            return self._opponent_team(team_name)
        return None

    def _apply_single_action(self, p_num, skill, eval_char, resolved_player=None):
        if resolved_player is None:
            target_team, target_player = self._find_player(p_num)
        else:
            target_team, target_player = resolved_player
        if not target_player:
            return None

        s = target_player["stats"]
        skill_map = {
            "A": ("att_tot", "att_pts", "att_err"),
            "B": ("blk_tot", "blk_pts", "blk_err"),
            "S": ("srv_tot", "srv_pts", "srv_err"),
        }
        if skill in skill_map:
            tot_k, pts_k, err_k = skill_map[skill]
            s[tot_k] += 1
            if eval_char == "#":
                s[pts_k] += 1
            elif eval_char == "=":
                s[err_k] += 1
        elif skill == "R":
            s["rec_tot"] += 1
            if eval_char == "#":
                s["rec_sharp"] += 1
            elif eval_char == "+":
                s["rec_prf"] += 1
            elif eval_char == "=":
                s["rec_err"] += 1
        elif skill == "P":
            s["pass_tot"] += 1
            if eval_char in ("#", "+"):
                s["pass_prf"] += 1
            elif eval_char == "=":
                s["pass_err"] += 1

        return (target_team, target_player["name"])

    def _register_point(self, team_name):
        self.teams[team_name]["score"] += 1
        self._mark_video_point()
        self._pulse_score(team_name)
        if self.serving_team != team_name:
            self.serving_team = team_name
            self.rotate_team(team_name, record_undo=False)
        return self.check_fivb_set_rules(team_name)

    def _resolve_side_action(self, side, p_num):
        resolved = self._find_player(p_num, side)
        if resolved[1]:
            return resolved
        return None

    def process_datavolley_command(self):
        raw = self.cmd_entry.get().strip().upper()
        if not raw:
            return
        self.cmd_entry.delete(0, "end")
        team_names = list(self.teams.keys())

        side_prefix = r"(?:(?P<side_code>[HG])|(?P<legacy_side>[12]):)?"
        sub_match = re.fullmatch(side_prefix + r"(?P<out_num>\d+)C(?P<in_num>\d+)", raw)
        if sub_match:
            values = sub_match.groupdict()
            side = values["side_code"] or (values["legacy_side"] + ":" if values["legacy_side"] else None)
            out_num, in_num = str(int(values["out_num"])), str(int(values["in_num"]))
            if side:
                resolved_side = side[0] if side.endswith(":") else side
                idx = {"H": 0, "G": 1, "1": 0, "2": 1}.get(resolved_side, -1)
                candidates = [team_names[idx]] if 0 <= idx < len(team_names) else []
            else:
                candidates = [name for name, team in self.teams.items()
                              if out_num in team["rotation"] and in_num in team["players"] and in_num not in team["rotation"]]
            valid = [name for name in candidates if out_num in self.teams[name]["rotation"]
                     and in_num in self.teams[name]["players"] and in_num not in self.teams[name]["rotation"]]
            if len(valid) != 1:
                self.log_message(f"Sub error/ambiguous team: {raw}")
                return
            team_name = valid[0]
            self._push_undo_snapshot()
            team = self.teams[team_name]
            team["rotation"][team["rotation"].index(out_num)] = in_num
            self.log_message(f"[{team_name}] #{out_num} -> #{in_num}")
            self.draw_volleystation_court(team_names[0], team_names[1])
            return

        # Parentheses link two actions into one outcome, even inside a longer
        # sequence. Parse the whole line before changing any match state.
        action_re = re.compile(r"(?:(?P<side_code>[HG])|(?P<legacy_side>[12]):)?(?P<num>\d+)(?P<skill>[ABSRP])(?P<eval>[+#=]?)")
        groups = []
        cursor = 0
        while cursor < len(raw):
            if raw[cursor] in " ,;\t":
                cursor += 1
                continue
            match = action_re.match(raw, cursor)
            if not match:
                self.log_message(f"Invalid code: {raw}")
                return
            group = [match]
            cursor = match.end()
            if cursor < len(raw) and raw[cursor] == "(":
                linked = action_re.match(raw, cursor + 1)
                if not linked or linked.end() >= len(raw) or raw[linked.end()] != ")":
                    self.log_message(f"Invalid linked code: {raw}")
                    return
                group.append(linked)
                cursor = linked.end() + 1
            groups.append(group)
        if not groups:
            self.log_message(f"Unknown code: {raw}")
            return

        parsed = []
        for group in groups:
            actions = []
            point_teams = set()
            for match in group:
                token = match.groupdict()
                side = token["side_code"] or (token["legacy_side"] + ":" if token["legacy_side"] else None)
                resolved = self._resolve_side_action(side, token["num"])
                if not resolved:
                    self.log_message(self.tr("err_ambiguous_player") + f" #{token['num']}")
                    return
                token["side"], token["resolved"] = side, resolved
                point_team = self._action_point_team(resolved[0], token["skill"], token["eval"])
                if point_team:
                    point_teams.add(point_team)
                actions.append(token)
            if len(point_teams) > 1:
                self.log_message(f"Conflicting point outcomes in linked code: {raw}")
                return
            parsed.append((actions, point_teams))

        self._push_undo_snapshot()
        for actions, point_teams in parsed:
            labels = []
            for token in actions:
                p_num, skill, eval_char = token["num"], token["skill"], token["eval"]
                self._apply_single_action(p_num, skill, eval_char, token["resolved"])
                labels.append(f"{token['side'] or ''}{p_num}{skill}{eval_char}")
            if len(labels) == 2:
                self.log_message(f"{labels[0]}({labels[1]})")
            else:
                self.log_message(f"{labels[0]}  {actions[0]['resolved'][1]['name']}")
            if point_teams and self._register_point(next(iter(point_teams))):
                return
        self.draw_volleystation_court(team_names[0], team_names[1])
        self.refresh_stats_table()


if __name__ == "__main__":
    app = VolleyStatsApp()
    app.mainloop()
