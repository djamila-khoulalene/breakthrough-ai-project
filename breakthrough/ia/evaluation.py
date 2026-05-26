"""Fonctions et classes d'évaluation heuristique des positions."""

from ..constantes import (
    WHITE, BLACK, EMPTY, WIN_SCORE,
    PST, PROXIMITY, RUN_BONUS_ME, RUN_PENALTY_OPP,
    MEDIUM, HARD,
)


# =============================================================
# ÉVALUATEUR DE BASE (Facile / Moyen / Difficile)
# =============================================================
class Evaluator:
    def __init__(self):
        self.WEIGHTS = {
            'win': WIN_SCORE,
            'material': 200,
            'protected': 25,
            'passed': 60,
            'mobility': 10,
            'center': 15,
            'defensive_wall': 40,
            'blocked_penalty': -20,
        }

    def evaluate(self, board_obj, player, phase):
        opponent = BLACK if player == WHITE else WHITE
        win, _ = board_obj.is_win(player)
        if win: return self.WEIGHTS['win']
        win, _ = board_obj.is_win(opponent)
        if win: return -self.WEIGHTS['win']
        return (self.evaluate_side(board_obj, player, phase)
                - self.evaluate_side(board_obj, opponent, phase))

    def evaluate_side(self, board_obj, player, phase):
        side_score = 0
        direction  = 1 if player == WHITE else -1
        base_rank  = 0 if player == WHITE else 7
        pawn_count = 0
        pieces_pos = []

        for r in range(8):
            for c in range(8):
                piece = board_obj.get_piece(r, c)
                if piece == player:
                    pawn_count += 1
                    dist = abs(r - base_rank)
                    pieces_pos.append((r, c))
                    pst_r = r if player == WHITE else 7 - r
                    side_score += PST[pst_r][c]
                    side_score += PROXIMITY[dist]
                    target_r = r + direction
                    if 0 <= target_r < 8:
                        if board_obj.get_piece(target_r, c) == player:
                            side_score += self.WEIGHTS['blocked_penalty']

        side_score += pawn_count * self.WEIGHTS['material']

        for r, c in pieces_pos:
            prev_r = r - direction
            if 0 <= prev_r < 8:
                for dc in (-1, 1):
                    prev_c = c + dc
                    if 0 <= prev_c < 8:
                        if board_obj.get_piece(prev_r, prev_c) == player:
                            side_score += self.WEIGHTS['protected']
            if 0 <= c + 1 < 8 and board_obj.get_piece(r, c + 1) == player:
                side_score += self.WEIGHTS['defensive_wall']

        for r, c in pieces_pos:
            if self.is_passed_pawn(board_obj, r, c, player):
                dist = abs(r - base_rank)
                side_score += (dist + 1) * self.WEIGHTS['passed']

        return side_score

    def is_passed_pawn(self, board_obj, r, c, player):
        direction = 1 if player == WHITE else -1
        opponent  = BLACK if player == WHITE else WHITE
        curr_r    = r + direction
        while 0 <= curr_r < 8:
            for dc in (-1, 0, 1):
                check_c = c + dc
                if 0 <= check_c < 8:
                    if board_obj.get_piece(curr_r, check_c) == opponent:
                        return False
            curr_r += direction
        return True


_BASE_EVALUATOR = Evaluator()


# =============================================================
# FONCTIONS AUXILIAIRES D'ANALYSE
# =============================================================
def _dir(player):
    return 1 if player == WHITE else -1


def _min_run_distance(board_obj, r, c, player):
    """BFS : nombre min de coups pour atteindre la ligne adverse."""
    if board_obj.get_piece(r, c) != player:
        return None
    goal = 7 if player == WHITE else 0
    if r == goal:
        return 0
    opp   = BLACK if player == WHITE else WHITE
    d     = _dir(player)
    queue = [(r, c, 0)]
    seen  = {(r, c)}
    head  = 0
    while head < len(queue):
        cr, cc, dist = queue[head]; head += 1
        nr = cr + d
        if not (0 <= nr < 8):
            continue
        for dc in (0, -1, 1):
            nc = cc + dc
            if not (0 <= nc < 8):
                continue
            cell = board_obj.get_piece(nr, nc)
            if cell == player:
                continue
            if cell == opp:
                if dc == 0:
                    continue
                if nr == goal:
                    return dist + 1
                continue
            if nr == goal:
                return dist + 1
            state = (nr, nc)
            if state not in seen:
                seen.add(state)
                queue.append((nr, nc, dist + 1))
    return None


def _best_run(board_obj, player, max_d=8):
    best = None
    for r in range(8):
        for c in range(8):
            if board_obj.get_piece(r, c) != player:
                continue
            raw = r if player == WHITE else (7 - r)
            if raw > max_d:
                continue
            rd = _min_run_distance(board_obj, r, c, player)
            if rd is not None and (best is None or rd < best):
                best = rd
    return best


def _count_runners(board_obj, player, max_d=3):
    count = 0
    for r in range(8):
        for c in range(8):
            if board_obj.get_piece(r, c) != player:
                continue
            raw = r if player == WHITE else (7 - r)
            if raw > max_d + 2:
                continue
            rd = _min_run_distance(board_obj, r, c, player)
            if rd is not None and rd <= max_d:
                count += 1
    return count


def _count_advanced(board_obj, player):
    count = 0
    for r in range(8):
        for c in range(8):
            if board_obj.get_piece(r, c) != player:
                continue
            adv = r if player == WHITE else (7 - r)
            if adv >= 4:
                count += 1
    return count


def _defenders_behind(board_obj, r, c, player):
    rear = r - _dir(player)
    if not (0 <= rear < 8):
        return 0
    count = 0
    if c > 0 and board_obj.get_piece(rear, c-1) == player: count += 1
    if c < 7 and board_obj.get_piece(rear, c+1) == player: count += 1
    return count


def _is_hanging(board_obj, r, c, player):
    if board_obj.get_piece(r, c) != player:
        return False
    if _defenders_behind(board_obj, r, c, player) > 0:
        return False
    if ((c > 0 and board_obj.get_piece(r, c-1) == player) or
            (c < 7 and board_obj.get_piece(r, c+1) == player)):
        return False
    opp   = BLACK if player == WHITE else WHITE
    src_r = r - _dir(opp)
    if not (0 <= src_r < 8):
        return False
    return ((c > 0 and board_obj.get_piece(src_r, c-1) == opp) or
            (c < 7 and board_obj.get_piece(src_r, c+1) == opp))


def _race_score_v2(board_obj, player):
    opp      = BLACK if player == WHITE else WHITE
    my_best  = _best_run(board_obj, player)
    opp_best = _best_run(board_obj, opp)

    if my_best is None and opp_best is None: return 0
    if my_best == 1:   return 15000
    if opp_best == 1:  return -15000

    if my_best is None:
        if opp_best == 2: return -5500
        if opp_best == 3: return -2000
        return -500
    if opp_best is None:
        if my_best == 2: return 5000
        if my_best == 3: return 1800
        return 420

    eff = (opp_best - my_best) + 0.5
    if eff >= 2:   return int(4500 + 800 * eff)
    if eff >  0:   return int(2200 + 1000 * eff)
    if eff == 0:   return 800
    if eff > -1:   return int(-2500 + 1000 * eff)
    return int(-5000 + 600 * eff)


def _multi_threat_penalty(board_obj, player):
    opp     = BLACK if player == WHITE else WHITE
    threats = []
    for r in range(8):
        for c in range(8):
            if board_obj.get_piece(r, c) != opp:
                continue
            rd = _min_run_distance(board_obj, r, c, opp)
            if rd is not None and rd <= 5:
                threats.append(rd)
    if len(threats) < 2:
        return 0
    threats.sort()
    penalty = 0
    weights = [1.0, 3.0, 5.0, 7.0]
    for k, d in enumerate(threats[:4]):
        w = weights[k]
        if d == 1:   penalty += int(10000 * w)
        elif d == 2: penalty += int(4000  * w)
        elif d == 3: penalty += int(1200  * w)
        elif d == 4: penalty += int(300   * w)
        elif d == 5: penalty += int(80    * w)
    return penalty


def _wing_runner_bonus(board_obj, player):
    bonus = 0
    for r in range(8):
        for c in (0, 7):
            if board_obj.get_piece(r, c) != player:
                continue
            rd = _min_run_distance(board_obj, r, c, player)
            if rd is not None:
                if rd == 1:   bonus += 2400
                elif rd == 2: bonus += 900
                elif rd == 3: bonus += 280
    return bonus


def _pawn_structure_score(board_obj, player):
    score = 0
    opp   = BLACK if player == WHITE else WHITE
    d     = _dir(player)
    for r in range(8):
        for c in range(8):
            if board_obj.get_piece(r, c) != player:
                continue
            adv     = r if player == WHITE else (7 - r)
            rear_r  = r - d
            front_r = r + d
            protected = (0 <= rear_r < 8 and
                         ((c > 0 and board_obj.get_piece(rear_r, c-1) == player) or
                          (c < 7 and board_obj.get_piece(rear_r, c+1) == player)))
            phalanx   = ((c > 0 and board_obj.get_piece(r, c-1) == player) or
                         (c < 7 and board_obj.get_piece(r, c+1) == player))
            if protected:
                score += 18 + 8 * adv
            if phalanx:
                score += 8
            if adv >= 3 and not protected:
                score -= 24 + 10 * adv
                if not phalanx:
                    score -= 14
            if not protected and 0 <= front_r < 8:
                if (board_obj.get_piece(front_r, c) == opp or
                    (c > 0 and board_obj.get_piece(front_r, c-1) == opp) or
                    (c < 7 and board_obj.get_piece(front_r, c+1) == opp)):
                    score -= 18
            rd = _min_run_distance(board_obj, r, c, player)
            if rd is not None and protected:
                if rd <= 2: score += 250
                elif rd == 3: score += 90
    return score


# =============================================================
# HEURISTIQUES PAR NIVEAU
# =============================================================
def eval_medium_v1(board_obj, player, phase=None):
    """Heuristique Moyen — évaluateur de base + bonus pour pions avancés."""
    opp = BLACK if player == WHITE else WHITE
    score = _BASE_EVALUATOR.evaluate(board_obj, player, phase)
    score += 35 * (_count_advanced(board_obj, player)
                   - _count_advanced(board_obj, opp))
    return score


def eval_hard_v3(board_obj, player, phase=None):
    """Heuristique Difficile — sans BFS pour rester rapide.

    Pondère plus fortement les pions avancés (coefficient 60 vs 35) et ajoute
    une pénalité pour les pions adverses très avancés (rangée >= 5).
    La profondeur de recherche supplémentaire fait le reste.
    """
    opp = BLACK if player == WHITE else WHITE
    score = _BASE_EVALUATOR.evaluate(board_obj, player, phase)

    my_adv = opp_adv = 0
    opp_danger = 0
    for r in range(8):
        for c in range(8):
            cell = board_obj.get_piece(r, c)
            if cell == player:
                adv = r if player == WHITE else (7 - r)
                if adv >= 4: my_adv += 1
            elif cell == opp:
                adv = r if opp == WHITE else (7 - r)
                if adv >= 4: opp_adv += 1
                if adv >= 5: opp_danger += 1

    score += 60 * (my_adv - opp_adv)
    score -= 120 * opp_danger

    return score


def eval_strong_v2(board_obj, player, phase=None):
    """Heuristique forte — un seul parcours du plateau, sans appels auxiliaires répétés."""
    opp = BLACK if player == WHITE else WHITE
    win, _ = board_obj.is_win(player)
    if win:  return WIN_SCORE
    win, _ = board_obj.is_win(opp)
    if win:  return -WIN_SCORE

    score          = 0
    direction      = _dir(player)
    run_multiplier = 1.25 if phase == "END" else 1.0

    my_best_run  = None
    opp_best_run = None
    opp_threats  = []

    for r in range(8):
        for c in range(8):
            cell = board_obj.get_piece(r, c)
            if cell == EMPTY:
                continue

            if cell == player:
                adv   = r if player == WHITE else (7 - r)
                score += 200 + PST[adv][c] + PROXIMITY[adv]

                rear      = r - direction
                defenders = 0
                if 0 <= rear < 8:
                    if c > 0 and board_obj.get_piece(rear, c-1) == player: defenders += 1
                    if c < 7 and board_obj.get_piece(rear, c+1) == player: defenders += 1
                if defenders == 2:   score += 60 + 12 * adv
                elif defenders == 1: score += 28 +  6 * adv

                if adv >= 3 and defenders == 0:
                    score -= 80 + 20 * adv
                    front = r + direction
                    if 0 <= front < 8:
                        if (board_obj.get_piece(front, c) == opp or
                            (c > 0 and board_obj.get_piece(front, c-1) == opp) or
                            (c < 7 and board_obj.get_piece(front, c+1) == opp)):
                            score -= 60

                if c > 0 and board_obj.get_piece(r, c-1) == player: score += 5
                if c < 7 and board_obj.get_piece(r, c+1) == player: score += 5

                if adv >= 2:
                    rd = _min_run_distance(board_obj, r, c, player)
                    if rd is not None:
                        bonus = RUN_BONUS_ME.get(rd, RUN_BONUS_ME[5])
                        score += int(bonus * run_multiplier)
                        if my_best_run is None or rd < my_best_run:
                            my_best_run = rd
                        if c in (0, 7) and rd <= 3:
                            wing_bonus = {1: 2400, 2: 900, 3: 280}.get(rd, 0)
                            score += wing_bonus

                    src_r  = r - _dir(opp)
                    hanging = (defenders == 0 and
                               c > 0 and board_obj.get_piece(r, c-1) != player and
                               c < 7 and board_obj.get_piece(r, c+1) != player and
                               0 <= src_r < 8 and
                               ((c > 0 and board_obj.get_piece(src_r, c-1) == opp) or
                                (c < 7 and board_obj.get_piece(src_r, c+1) == opp)))
                    if hanging:
                        edge_factor = 1.35 if c in (0, 7) else 1.0
                        score -= int((190 + 45 * adv) * edge_factor)
                        if rd is not None and rd <= 3:
                            score -= int((240 - 50 * rd) * edge_factor)

            else:  # cell == opp
                adv_o = r if opp == WHITE else (7 - r)
                score -= 200 + PST[adv_o][c] + PROXIMITY[adv_o]

                if adv_o >= 2:
                    rd_o = _min_run_distance(board_obj, r, c, opp)
                    if rd_o is not None:
                        if opp_best_run is None or rd_o < opp_best_run:
                            opp_best_run = rd_o
                        if rd_o <= 5:
                            opp_threats.append(rd_o)

                        rear_opp      = r - _dir(opp)
                        defenders_opp = 0
                        if 0 <= rear_opp < 8:
                            if c > 0 and board_obj.get_piece(rear_opp, c-1) == opp: defenders_opp += 1
                            if c < 7 and board_obj.get_piece(rear_opp, c+1) == opp: defenders_opp += 1
                        support_factor = 1.0 + 0.25 * defenders_opp
                        edge_factor    = (1.8 if c in (0, 7) else 1.0) * support_factor
                        penalty        = RUN_PENALTY_OPP.get(rd_o, RUN_PENALTY_OPP[5])
                        score -= int(penalty * edge_factor * run_multiplier)

                        if c in (0, 7) and rd_o <= 3:
                            wing_b = {1: 2400, 2: 900, 3: 280}.get(rd_o, 0)
                            score -= wing_b

                    src_r_o = r - _dir(player)
                    hanging_o = (0 <= src_r_o < 8 and
                                 ((c > 0 and board_obj.get_piece(src_r_o, c-1) == player) or
                                  (c < 7 and board_obj.get_piece(src_r_o, c+1) == player)))
                    if hanging_o:
                        rear_opp2      = r - _dir(opp)
                        defenders_opp2 = 0
                        if 0 <= rear_opp2 < 8:
                            if c > 0 and board_obj.get_piece(rear_opp2, c-1) == opp: defenders_opp2 += 1
                            if c < 7 and board_obj.get_piece(rear_opp2, c+1) == opp: defenders_opp2 += 1
                        if defenders_opp2 == 0:
                            edge_factor = 1.25 if c in (0, 7) else 1.0
                            score += int((150 + 40 * adv_o) * edge_factor)

    if my_best_run is not None or opp_best_run is not None:
        if my_best_run is None:
            race = {2: -5500, 3: -2000}.get(opp_best_run, -500)
        elif opp_best_run is None:
            race = {2: 5000, 3: 1800}.get(my_best_run, 420)
        else:
            if my_best_run == 1:  race = 15000
            elif opp_best_run == 1: race = -15000
            else:
                race_advantage = (opp_best_run - my_best_run) + 0.5
                if race_advantage >= 2:   race = int(4500 + 800 * race_advantage)
                elif race_advantage > 0:  race = int(2200 + 1000 * race_advantage)
                elif race_advantage == 0: race = 800
                elif race_advantage > -1: race = int(-2500 + 1000 * race_advantage)
                else:                     race = int(-5000 + 600 * race_advantage)
        score += race

    if len(opp_threats) >= 2:
        opp_threats.sort()
        weights = [1.0, 3.0, 5.0, 7.0]
        for k, d in enumerate(opp_threats[:4]):
            w = weights[k]
            pen = {1: int(10000*w), 2: int(4000*w), 3: int(1200*w),
                   4: int(300*w),   5: int(80*w)}.get(d, 0)
            score -= pen

    return score


def eval_expert_v2(board_obj, player, phase=None):
    """Heuristique experte — étend eval_strong_v2 avec mobilité, structure de pions,
    pions accrochés (hanging pawns) et comptage multi-coureurs."""
    opp = BLACK if player == WHITE else WHITE
    win, _ = board_obj.is_win(player)
    if win:  return WIN_SCORE
    win, _ = board_obj.is_win(opp)
    if win:  return -WIN_SCORE

    score = eval_strong_v2(board_obj, player, phase)

    score += 3 * len(board_obj.get_legal_moves(player))
    score -= 3 * len(board_obj.get_legal_moves(opp))

    score += _pawn_structure_score(board_obj, player)
    score -= _pawn_structure_score(board_obj, opp)

    for pl, sign in ((player, -1), (opp, +1)):
        for r in range(8):
            for c in range(8):
                if board_obj.get_piece(r, c) != pl:
                    continue
                adv = r if pl == WHITE else (7 - r)
                if adv < 2 or not _is_hanging(board_obj, r, c, pl):
                    continue
                edge    = 1.35 if c in (0, 7) else 1.0
                penalty = int((150 + 45 * adv) * edge)
                rd      = _min_run_distance(board_obj, r, c, pl)
                if rd is not None and rd <= 3:
                    penalty += int((260 - 60 * rd) * edge)
                score += sign * penalty

    score += 220 * _count_advanced(board_obj, player)
    score -= 280 * _count_advanced(board_obj, opp)

    my_run  = _best_run(board_obj, player, max_d=6)
    opp_run = _best_run(board_obj, opp,    max_d=6)

    if opp_run == 1:   score -= 25000
    elif opp_run == 2: score -= 10000
    elif opp_run == 3: score -= 4000
    elif opp_run == 4: score -= 1200

    if my_run == 1:    score += 18000
    elif my_run == 2:  score += 7000
    elif my_run == 3:  score += 2500
    elif my_run == 4:  score += 700

    my_runners  = _count_runners(board_obj, player, max_d=3)
    opp_runners = _count_runners(board_obj, opp,    max_d=3)
    if my_runners  >= 2: score += 4000 * (my_runners  - 1)
    if opp_runners >= 2: score -= 6000 * (opp_runners - 1)

    return score
