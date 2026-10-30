"""Point d'entrée de l'application et orchestration des parties/tournois d'IA."""

from __future__ import annotations

import argparse
import itertools
import math
import sys
import time
from typing import Any

from core.board import ManicMinelayers, PlayerId
from core.gui import GameGUI
from players.base import Player
from players.human import Human
from players.mcts import MCTS
from players.minmax import MinMax
from players.stupid_bot import StupidBot
from players.tactic import Tactic

TOURNAMENT_BOTS = [
	"StupidBot",
	"Tactic",
	"MinMax-H1",
	"MinMax-H2",
	"MCTS",
]


def create_game(rows: int = 5, columns: int = 10) -> ManicMinelayers:
	"""Construit et retourne une nouvelle partie avec les dimensions choisies."""
	return ManicMinelayers(rows=rows, columns=columns)


def make_bot(
	bot_name: str,
	game: ManicMinelayers,
	player_id: PlayerId,
	seed: int | None = None,
) -> Player:
	"""Fabrique une instance de joueur selon le nom du bot demandé."""
	if bot_name == "StupidBot":
		# StupidBot
		return StupidBot(game, player_id, seed=seed)
	elif bot_name == "Tactic":
		# Tactic
		return Tactic(game, player_id)
	elif bot_name == "MinMax-H1":
		# MinMax
		return MinMax(game, player_id, max_depth=3, heuristic_id=1, seed=seed)
	elif bot_name == "MinMax-H2":
		# MinMax
		return MinMax(game, player_id, max_depth=3, heuristic_id=2, seed=seed)
	elif bot_name == "MCTS":
		# MCTS
		return MCTS(game, player_id, max_iterations=200, max_time_seconds=0.15, seed=seed)
	else:
		raise ValueError(f"Bot inconnu: {bot_name}")


def play_match(
	game: ManicMinelayers,
	player_one: Player,
	player_two: Player,
	gui: GameGUI | None = None,
	bot_delay: float = 0.25,
) -> PlayerId | None:
	"""Fait jouer une partie complète entre deux joueurs jusqu'à son terme.

	- Alterne les tours entre joueur 1 et joueur 2.
	- Met à jour l'interface graphique à chaque coup si la GUI est fournie.
	- Retourne l'identifiant du gagnant (1 ou 2), ou None en cas d'égalité.
	"""
	if gui is not None:
		gui.show()
		gui.draw_board()
		gui.update()

	while not game.game_over:
		current_id = game.current_player
		current_player = player_one if current_id == 1 else player_two

		if gui is not None and not isinstance(current_player, Human) and bot_delay > 0:
			time.sleep(bot_delay)

		move = current_player.choose_move()
		game.play_move(move)

		if gui is not None:
			gui.draw_board()
			gui.update()

	if gui is not None:
		gui.draw_board()
		gui.update()

	return game.get_winner()


def play_match_with_stats(
	game: ManicMinelayers,
	player_one: Player,
	player_two: Player,
) -> tuple[PlayerId | None, int, float, float]:
	"""Joue un match sans affichage et chronomètre le temps de décision de chaque joueur.

	Retourne : (vainqueur, nombre_de_coups, temps_total_j1, temps_total_j2)
	"""
	moves_count = 0
	time_j1 = 0.0
	time_j2 = 0.0

	while not game.game_over:
		current_id = game.current_player
		current_player = player_one if current_id == 1 else player_two

		start_t = time.perf_counter()
		move = current_player.choose_move()
		elapsed = time.perf_counter() - start_t

		if current_id == 1:
			time_j1 += elapsed
		else:
			time_j2 += elapsed

		game.play_move(move)
		moves_count += 1

	return game.get_winner(), moves_count, time_j1, time_j2


def run_tournament(
	games_per_pair: int = 10,
	bots: list[str] | None = None,
	verbose: bool = True,
) -> dict[str, Any]:
	"""Organise un tournoi complet entre tous les types de bots.

	- Fait s'affronter chaque paire de bots (A vs B et B vs A).
	- Alterne qui commence pour mesurer l'effet du premier joueur (avantage J1).
	- Calcule les taux de victoire, nuls, défaites et temps moyen par coup.
	- Affiche un tableau récapitulatif clair dans le terminal.
	"""
	if bots is None:
		bots = list(TOURNAMENT_BOTS)

	if verbose:
		print("=" * 75)
		print(f"LANCEMENT DU TOURNOI MANIC MINELAYERS ({len(bots)} BOTS)")
		print(
			f"Format : {games_per_pair * 2} parties par couple "
			f"({games_per_pair} Aller en J1 + {games_per_pair} Retour en J2)"
		)
		print(f"Participants : {', '.join(bots)}")
		print("=" * 75)

	leaderboard: dict[str, dict[str, Any]] = {
		b: {
			"played": 0,
			"wins": 0,
			"losses": 0,
			"draws": 0,
			"total_time": 0.0,
			"total_moves": 0,
		}
		for b in bots
	}

	h2h: dict[str, dict[str, dict[str, int]]] = {
		b1: {b2: {"wins": 0, "losses": 0, "draws": 0} for b2 in bots}
		for b1 in bots
	}

	total_j1_wins = 0
	total_j2_wins = 0
	total_draws = 0
	total_matches = 0

	pairings = list(itertools.permutations(bots, 2))
	total_pairings = len(pairings)

	start_tournament_time = time.perf_counter()

	for idx, (bot1_name, bot2_name) in enumerate(pairings, start=1):
		if verbose:
			sys.stdout.write(
				f"\r[{idx}/{total_pairings}] Matchs : {bot1_name} (J1) vs {bot2_name} (J2)... "
			)
			sys.stdout.flush()

		for i in range(games_per_pair):
			game = create_game()
			p1 = make_bot(bot1_name, game, 1, seed=idx * 1000 + i)
			p2 = make_bot(bot2_name, game, 2, seed=idx * 2000 + i)

			winner, moves, t1, t2 = play_match_with_stats(game, p1, p2)

			total_matches += 1
			leaderboard[bot1_name]["played"] += 1
			leaderboard[bot2_name]["played"] += 1
			leaderboard[bot1_name]["total_time"] += t1
			leaderboard[bot2_name]["total_time"] += t2
			leaderboard[bot1_name]["total_moves"] += math.ceil(moves / 2)
			leaderboard[bot2_name]["total_moves"] += math.floor(moves / 2)

			if winner == 1:
				total_j1_wins += 1
				leaderboard[bot1_name]["wins"] += 1
				leaderboard[bot2_name]["losses"] += 1
				h2h[bot1_name][bot2_name]["wins"] += 1
				h2h[bot2_name][bot1_name]["losses"] += 1
			elif winner == 2:
				total_j2_wins += 1
				leaderboard[bot1_name]["losses"] += 1
				leaderboard[bot2_name]["wins"] += 1
				h2h[bot1_name][bot2_name]["losses"] += 1
				h2h[bot2_name][bot1_name]["wins"] += 1
			else:
				total_draws += 1
				leaderboard[bot1_name]["draws"] += 1
				leaderboard[bot2_name]["draws"] += 1
				h2h[bot1_name][bot2_name]["draws"] += 1
				h2h[bot2_name][bot1_name]["draws"] += 1

	elapsed_tournament = time.perf_counter() - start_tournament_time

	if verbose:
		print("\r" + " " * 75 + "\r", end="")
		print("\n" + "=" * 75)
		print(f"TOURNOI TERMINE EN {elapsed_tournament:.2f} SECONDES ({total_matches} PARTIES)")
		print("=" * 75)

		print("\nCLASSEMENT GENERAL DES BOTS :\n")
		print(
			f"{'Rang':<5} {'IA / Bot':<14} {'Parties':<9} {'Victoires':<10} {'Nuls':<6} {'Défaites':<9} {'Winrate':<9} {'Temps/coup'}"
		)
		print("-" * 75)

		sorted_bots = sorted(
			bots,
			key=lambda b: (leaderboard[b]["wins"] / max(1, leaderboard[b]["played"])),
			reverse=True,
		)

		for rank, b in enumerate(sorted_bots, start=1):
			st = leaderboard[b]
			winrate = (st["wins"] / max(1, st["played"])) * 100
			avg_ms = (
				(st["total_time"] / max(1, st["total_moves"])) * 1000
				if st["total_moves"] > 0
				else 0.0
			)
			print(
				f"{rank:<5} {b:<14} {st['played']:<9} {st['wins']:<10} {st['draws']:<6} {st['losses']:<9} {winrate:>6.1f} %  {avg_ms:>6.2f} ms"
			)

		print("\n" + "-" * 75)
		print("CONFRONTATIONS DIRECTES ENTRE COUPLES DE BOTS :\n")
		print(
			f"{'Confrontation (Bot A vs Bot B)':<34} {'Vict. A':<10} {'Nuls':<8} {'Vict. B':<10} {'Dominant'}"
		)
		print("-" * 75)
		couples = list(itertools.combinations(bots, 2))
		for b1, b2 in couples:
			wins_b1 = h2h[b1][b2]["wins"]
			wins_b2 = h2h[b1][b2]["losses"]
			draws_pair = h2h[b1][b2]["draws"]
			if wins_b1 > wins_b2:
				dominant = f"{b1} (+{wins_b1 - wins_b2})"
			elif wins_b2 > wins_b1:
				dominant = f"{b2} (+{wins_b2 - wins_b1})"
			else:
				dominant = "Égalité"
			label = f"{b1} vs {b2}"
			print(
				f"{label:<34} {wins_b1:<10} {draws_pair:<8} {wins_b2:<10} {dominant}"
			)

		print("\n" + "-" * 75)
		print("EFFET DU PREMIER JOUEUR (AVANTAGE JOUEUR 1) :\n")
		p1_rate = (total_j1_wins / total_matches) * 100 if total_matches else 0
		p2_rate = (total_j2_wins / total_matches) * 100 if total_matches else 0
		draw_rate = (total_draws / total_matches) * 100 if total_matches else 0

		print(f"  - Victoires Joueur 1 (commence) : {total_j1_wins:>4} ({p1_rate:.1f} %)")
		print(f"  - Victoires Joueur 2 (second)   : {total_j2_wins:>4} ({p2_rate:.1f} %)")
		print(f"  - Matchs nuls                   : {total_draws:>4} ({draw_rate:.1f} %)")
		print("=" * 75 + "\n")

	return {
		"total_matches": total_matches,
		"elapsed_seconds": elapsed_tournament,
		"starting_player_stats": {
			"player_1_wins": total_j1_wins,
			"player_2_wins": total_j2_wins,
			"draws": total_draws,
		},
		"leaderboard": leaderboard,
		"head_to_head": h2h,
	}


def main() -> None:
	"""Point d'entrée de l'application : lance le menu interactif ou le tournoi."""
	parser = argparse.ArgumentParser(
		description="Manic Minelayers - Jeu du Cavalier, IA et Tournoi comparatif"
	)
	parser.add_argument(
		"--tournament",
		"-t",
		action="store_true",
		help="Lancer le tournoi comparatif entre tous les bots (en console)",
	)
	parser.add_argument(
		"--results",
		"-r",
		action="store_true",
		help="Afficher immédiatement les résultats officiels du tournoi de 126 parties par couple",
	)
	parser.add_argument(
		"--games",
		"-g",
		type=int,
		default=63,
		help=(
			"Nombre de manches par sens (par défaut: 63, soit 126 parties par couple aller/retour, "
			"total 1260 parties. Ou passer 126 pour 126 manches par sens)."
		),
	)
	args = parser.parse_args()

	if args.tournament:
		if args.results:
			from tournament import print_official_tournament_results

			print_official_tournament_results()
		else:
			run_tournament(games_per_pair=args.games)
	else:
		print("Lancement de Manic Minelayers avec interface graphique...")
		gui = GameGUI(cell_size=72, title="Manic Minelayers - Menu Principal")
		try:
			gui.run_with_menu()
		except KeyboardInterrupt:
			print("\nApplication fermée par l'utilisateur.")
		finally:
			gui.close()


if __name__ == "__main__":
	main()
