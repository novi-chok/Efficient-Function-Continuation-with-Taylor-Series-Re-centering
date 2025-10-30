import math
import numpy
from matplotlib import pyplot
import progressbar
from enum import IntEnum
from typing import Iterator

class Point(IntEnum):
	UNREACHED = -1
	MINE = -2

class Minefield:
	def __init__(self, resolution: int, start: tuple[int, int], mines: list[tuple[int, int]]) -> None:
		self.map = numpy.full((resolution, resolution), Point.UNREACHED)
		self.map[*start] = 0
		self.latest_points = [start]
		self.mines = mines
		for mine_coordinates in mines:
			self.map[*mine_coordinates] = Point.MINE
		self.progress = progressbar.ProgressBar(max_value=resolution ** 2 - len(mines))
		self._navigate()
	
	@staticmethod
	def _get_square_distance(x_coordinate1: int, y_coordinate1: int, x_coordinate2: int, y_coordinate2: int) -> int:
			return (x_coordinate1 - x_coordinate2) ** 2 + (y_coordinate1 - y_coordinate2) ** 2
	
	def _get_nearest_mine_square_distance(self, x_coordinate: int, y_coordinate: int) -> int:
			nearest_mine_square_distance: int = math.inf
			for mine_coordinates in self.mines:
				mine_square_distance: int = Minefield._get_square_distance(x_coordinate, y_coordinate, *mine_coordinates)
				if mine_square_distance < nearest_mine_square_distance:
					nearest_mine_square_distance = mine_square_distance
			return nearest_mine_square_distance
	
	def _enumerate_square(self, center: tuple[int, int], radius: int) -> Iterator[tuple[tuple[int, int], int]]:
		lowest_x_coordinate: int = max(0, center[0] - radius)
		uppermost_x_coordinate: int = min(center[0] + radius, self.map.shape[0])
		lowest_y_coordinate: int = max(0, center[1] - radius)
		uppermost_y_coordinate: int = min(center[1] + radius, self.map.shape[1])

		square = self.map[lowest_x_coordinate:uppermost_x_coordinate, lowest_y_coordinate:uppermost_y_coordinate]

		for relative_coordinates, value in numpy.ndenumerate(square):
			yield ((relative_coordinates[0] + lowest_x_coordinate, relative_coordinates[1] + lowest_y_coordinate), value)

	def _navigate(self) -> None:
		new_points: list[tuple[int, int]] = []
		new_distance: int = 1
		while self.latest_points:
			for latest_point_coordinates in self.latest_points:
				square_radius: int = self._get_nearest_mine_square_distance(*latest_point_coordinates)
				for coordinates, value in self._enumerate_square(latest_point_coordinates, math.isqrt(square_radius)):
					if value == Point.UNREACHED and self._get_square_distance(*coordinates, *latest_point_coordinates) <= square_radius:
						self.map[*coordinates] = new_distance
						new_points.append(coordinates)
				self.progress.increment()
			new_distance += 1
			self.latest_points = new_points
			new_points = []
		self.progress.finish()

	def display(self) -> None:
		pyplot.imshow(self.map, interpolation=None)
		pyplot.show()



	