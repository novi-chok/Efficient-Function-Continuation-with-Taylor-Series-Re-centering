import math
from tabulate import tabulate
import numpy
from matplotlib import pyplot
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
		self._navigate()
	
	@staticmethod
	def get_distance(x_coordinate1: int, y_coordinate1: int, x_coordinate2: int, y_coordinate2: int) -> float:
			return math.sqrt((x_coordinate1 - x_coordinate2) ** 2 + (y_coordinate1 - y_coordinate2) ** 2)
	
	def get_nearest_mine_distance(self, x_coordinate: int, y_coordinate: int) -> float:
			nearest_mine_distance: float = float('inf')
			for mine_coordinates in self.mines:
				mine_distance: float = Minefield.get_distance(x_coordinate, y_coordinate, *mine_coordinates)
				if mine_distance < nearest_mine_distance:
					nearest_mine_distance = mine_distance
			return nearest_mine_distance
	
	@staticmethod
	def relative_square_section_enumerate(matrix: numpy.ndarray, center: tuple[int, int], radius: float) -> Iterator[tuple[tuple[int, int], int]]:
		lowest_x_coordinate: int = max(0, math.ceil(center[0] - radius))
		uppermost_x_coordinate: int = min(math.floor(center[0] + radius), matrix.shape[0])
		lowest_y_coordinate: int = max(0, math.ceil(center[1] - radius))
		uppermost_y_coordinate: int = min(math.floor(center[1] + radius), matrix.shape[1])

		square = matrix[lowest_x_coordinate:uppermost_x_coordinate, lowest_y_coordinate:uppermost_y_coordinate]

		for relative_coordinates, value in numpy.ndenumerate(square):
			yield ((relative_coordinates[0] + lowest_x_coordinate, relative_coordinates[1] + lowest_y_coordinate), value)

	def _navigate(self) -> None:
		new_points: list[tuple[int, int]] = []
		new_distance: int = 1
		while self.latest_points:
			for latest_point_coordinates in self.latest_points:
				radius: float = self.get_nearest_mine_distance(*latest_point_coordinates)
				for coordinates, value in Minefield.relative_square_section_enumerate(self.map, latest_point_coordinates, radius):
					if value == Point.UNREACHED and Minefield.get_distance(*coordinates, *latest_point_coordinates) <= radius:
						self.map[*coordinates] = new_distance
						new_points.append(coordinates)
			print(f'Move {new_distance}')
			new_distance += 1
			
			self.latest_points = new_points
			new_points = []

	def display(self) -> None:
		pyplot.imshow(self.map, interpolation=None)
		pyplot.show()



	