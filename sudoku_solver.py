import time
from dataclasses import dataclass

@dataclass
class sudokuresult:
    puzzle: list[int]
    stats: dict[str, float | int]

class InvalidPuzzleError(ValueError):
	"""Raised when the input puzzle format or starting clues are invalid."""

class UnsolvablePuzzleError(Exception):
	"""Raised when no valid Sudoku solution exists for the puzzle."""

class _sudokupuzzle:
	def __init__(self, puzzle: list[int]) -> None:
		"""
		Validate and initialize a Sudoku puzzle board from an 81-element list of integers (0-9).

		Args:
			puzzle (list[int]): 81-element list representing the Sudoku grid (0 for empty cells).

		Raises:
			TypeError: puzzle is not a list type
			InvalidPuzzleError: puzzle is not 81 elements long or contains invalid values/types
			UnsolvablePuzzleError: starting clues conflict with Sudoku rules
		"""
		if (self.is_puzzle_valid(puzzle)):
			# Copy so mutating the puzzle during solving doesn't surprise the caller
			self.puzzle = puzzle.copy()
			self.original = puzzle.copy()
			
			for i in range(0, 81):
				if (puzzle[i] > 0 and not self.is_valid(i, puzzle[i])):
					raise UnsolvablePuzzleError("Puzzle has an invalid starting point")

	@staticmethod
	def is_puzzle_valid(puzzle: list[int]) -> bool:
		"""
		Validate that puzzle is a list of 81 integers with values in the range 0-9.

		Args:
			puzzle (list[int]): Candidate Sudoku board list.

		Returns:
			bool: True if validation passes.

		Raises:
			TypeError: puzzle is not a list.
			InvalidPuzzleError: puzzle length is not 81 or an element is not an int in 0-9.
		"""
		if (not isinstance(puzzle, list)):
			raise TypeError("puzzle must be a list of integers")

		if (len(puzzle) != 81):
			raise InvalidPuzzleError(f"puzzle must have exactly 81 elements, got {len(puzzle)}")

		if (not all(type(val) is int and 0 <= val <= 9 for val in puzzle)):
			raise InvalidPuzzleError("puzzle elements must be integers from 0 to 9")

		return True


	@staticmethod
	def get_row_num(index: int) -> int:
		"""
		Calculate the row number (0-8) from the index (0-80)

		Args:
			index (int): Index of the puzzle

		Returns:
			int: row number
		"""
		return index // 9

	@staticmethod
	def get_col_num(index: int) -> int:
		"""
		Calculate the column number (0-8) from the index (0-80)

		Args:
			index (int): Index of the puzzle

		Returns:
			int: column number
		"""
		return index % 9

	@staticmethod
	def get_block_num(index: int) -> int:
		"""
		Determine the block number from the index (0-80). Blocks are:
		0 1 2
		3 4 5
		6 7 8

		Args:
			index (int): Index of the puzzle

		Returns:
			int: block number
		"""
		row_num = _sudokupuzzle.get_row_num(index)
		col_num = _sudokupuzzle.get_col_num(index)

		return ((row_num // 3) * 3) + (col_num // 3)

	def row_valid(self, index: int, value: int) -> bool:
		"""
		Determine if a given value is acceptable in the given index with respect to the row.

		Args:
			index (int): Index of the puzzle
			value (int): value to be set at that index - need to verify

		Returns:
			bool: valid or not
		"""
		# Determine the row number to know what index the row starts on
		row_num = self.get_row_num(index)
		start 	= row_num * 9
		end 	= start + 9

		# print(f"row:{row_num} ", end="")
		# Iterate over from start of the row till end
		for i in range(start, end):
			# print(f"r[{i}]={self.puzzle[i]} ", end="")
			if (index != i and self.puzzle[i] == value):
				return False
		# print()

		return True

	def col_valid(self, index: int, value: int) -> bool:
		"""
		Determine if a value is valid for the column it is in

		Args:
			index (int): Index of the puzzle
			value (int): value desired to be put there

		Returns:
			bool: valid or not
		"""
		# When you have the first column number it gets easier
		col_num = self.get_col_num(index)

		# print(f"col:{col_num} ", end="")
		for i in range(9):
			col_index = (i * 9) + col_num
			# print(f"c[{col_index}]={puzzle[col_index]} ", end="")
			if (index != col_index and self.puzzle[col_index] == value):
				return False
		# print()

		return True

	def block_valid(self, index: int, value: int) -> bool:
		"""
		Determine if a value is valid for the block it is in

		Args:
			index (int): Index of the puzzle
			value (int): value to put in that index

		Returns:
			bool: valid or not
		"""
		row_num_block	= self.get_row_num(index) // 3
		col_num_block	= self.get_col_num(index) // 3


		start = ((row_num_block * 3) * 9) + (col_num_block * 3)

		block_num = self.get_block_num(index)

		for i in range(9):
			row		= i % 3
			col 	= i // 3

			block_index	= (start + row) + (col * 9)
			# print(f"b[{block_index}]={puzzle[block_index]} ", end="")
			if (index != block_index and self.puzzle[block_index] == value):
				return False
		# print()

		return True

	def is_valid(self, index: int, value: int) -> bool:
		"""
		The heart of the sudoku solving. Can this value go here? Only if it is valid in 
		its row, col, and block.

		Args:
			index (int): Index of the puzzle
			value (int): value to put in that index

		Returns:
			bool: _description_
		"""
		return (
			self.row_valid(index, value)
			and self.col_valid(index, value)
			and self.block_valid(index, value)
		)

	def guess_value(self, index: int, start_val) -> int:
			"""
			Find the first valid candidate value in start_val..9 for the given cell index.

			Args:
				index (int): Index of the puzzle (0-80)
				start_val (int): First candidate digit to test

			Returns:
				int: First valid candidate value, or None if none are valid
			"""
			# print(f"Guessing index {index}. ", end="")
			for i in range(start_val, 10):
				# print(f"{i}...", end="")
				if (self.is_valid(index, i)):
					return i

class sudokusolver:
	def print_puzzle(self, puzzle: list[int]) -> list[int]:
		"""
		Print out the puzzle formatted into 9 rows and 3x3 blocks.

		Args:
			puzzle (list[int]): 81-element list representing the Sudoku grid.
		"""
		# Iterate through 0-80
		for i in range(81):
			# Subsequent print() calls use end="" so this is our way of knowing to add a new line
			if (i > 0 and (i % 9 == 0)):
				print()

			# Print a line of hyphens to show all blocks
			if (i > 0 and (i % 27 == 0)):
				print("-" * 21)

			# Print the | to show the blocks
			if ((i % 9 > 0) and (i % 3 == 0)):
				print("| ", end="")

			print(f"{puzzle[i]} ".replace("0", "-"), end="")

		# End on a new line
		print()

	def print_stats(self) -> None:
		"""
		Print out the statistics object - not very pretty
		"""
		return
	
	def get_stats(self) -> dict:
		"""
		Get the statistics object when done

		Returns:
			dict: {
				totaltimems: [int], total milliseconds spent iterating
				totalguesses: [int], amount of times it had to guess a value for a slot
				spacestofill: [int], before solving, the amount of empy spaces to fil
				totalregressions: [int], amount of times solver had to decrement its index and try a different value
				totaltries: [int], amount of times the puzzle had to be started from the beginning
			}
		"""

		return None

	def bruteforce_solver(self, puzzle: list[int]) -> list[int]:
		"""
		Solve the puzzle using iterative backtracking and return the result with run statistics.

		Args:
			puzzle (list[int]): 81-element list representing the Sudoku grid.

		Returns:
			sudokuresult: Dataclass containing the solved puzzle list and statistics dict.

		Raises:
			TypeError: puzzle is not a list.
			InvalidPuzzleError: puzzle format or values are invalid.
			UnsolvablePuzzleError: puzzle has conflicting starting clues or no valid solution.
		"""
		# Copy the original and store it. When regressing, we need to know there there was originally a value in that index
		sudoku		= _sudokupuzzle(puzzle)
		statistics 	= {}

		# Iterate until we are solved
		index 	= 0
		solved	= False
		regress = False

		regressions = 0
		guesses		= 0
		retries		= 0
		blanks		= sudoku.original.count(0)
		first_index	= None

		starttime = time.perf_counter()
		while (not solved):
			# Determine the original value and the current one
			og 		= sudoku.original[index]
			value 	= sudoku.puzzle[index]
			
			# Determine if we need to make a guess or just proceed with the original value
			if (og > 0):
				# Proceed with the original value
				value = og

			elif (value == 0):
				# Record the first index to make sure we count our retries
				if (first_index == None):
					first_index = index

				# No value previously, so we start our guessing from 1
				value = sudoku.guess_value(index, 1)

				# Still no value, so we need to regress
				if (value == None):
					regress = True

			else:
				# This spot already had a value so lets reset it and try agaoin.
				sudoku.puzzle[index] = 0
				value	= sudoku.guess_value(index, value + 1)
				# Regress if we didn't get a valid guess
				regress = (value == None)

			if (regress):
				# When regressing, we need to decrement the index, 
				# consider if we have completely failed, and track regressiosn and retries				index		-= 1
				index		-= 1
				regressions += 1
				if (index < first_index):
					raise UnsolvablePuzzleError("Puzzle is unsolvable")					
				elif (index == first_index):
					retries += 1
			else:
				# Otherwise regress is false so we just set the value
				# and move onward - track guesses and the index
				sudoku.puzzle[index] = value
				guesses += 1
				index	+= 1

				if (index > 80):
					# Success
					solved = True

		elapsedtime = time.perf_counter() - starttime

		statistics['totaltimems']		= elapsedtime * 1000
		statistics['totalguesses'] 		= guesses
		statistics['spacestofill']		= blanks
		statistics['totalregressions'] 	= regressions
		statistics['totaltries']		= retries

		return sudokuresult(sudoku.puzzle, statistics)

	def elimination_solver(self, puzzle: list[int], verbose_mode: bool = False) -> list[int]:
		"""
		Solve the puzzle using iterative single-candidate elimination and return the result with statistics.

		Args:
			puzzle (list[int]): 81-element list representing the Sudoku grid.
			verbose_mode (bool): Whether to print progress after each full-grid pass.

		Returns:
			sudokuresult: Dataclass containing the solved puzzle list and statistics dict.

		Raises:
			TypeError: puzzle is not a list.
			InvalidPuzzleError: puzzle format or values are invalid.
			UnsolvablePuzzleError: puzzle has conflicting starting clues or cannot be solved by elimination.
		"""

		# Main idea here is to iterate through the whole puzzle.
		# For every unsolved slot, iterate through potential matches
		# If only one potential answer, solve that slot and move on
		# Recurse until done or no more. Then what?

		sudoku				= _sudokupuzzle(puzzle)
		statistics = {}

		solved		= False
		index		= 0
		iterations 	= 0
		num_solved	= 0
		blanks		= sudoku.puzzle.count(0)

		starttime = time.perf_counter()
		while (not solved):
			value = sudoku.puzzle[index]

			if (value == 0):
				potentials = []
				for i in range(1, 10):
					if (sudoku.is_valid(index, i)):
						potentials.append(i)

				if (len(potentials) == 1):
					sudoku.puzzle[index] = potentials[0]
					num_solved += 1

			if (sudoku.puzzle.count(0) == 0):
				break

			index += 1
			if (index > 80):
				if (num_solved == 0):
					raise UnsolvablePuzzleError("Puzzle is unsolvable")					
				
				iterations 	+= 81
				if (verbose_mode):
					print(f"Iteration {iterations} done. {num_solved} resolved..")

				index 		= 0
				num_solved	= 0

		elapsedtime = time.perf_counter() - starttime

		statistics['totaltimems']		= elapsedtime * 1000
		statistics['totalguesses'] 		= 0
		statistics['spacestofill']		= blanks
		statistics['totalregressions'] 	= 0
		statistics['totaltries']		= iterations
		
		return sudokuresult(sudoku.puzzle, statistics)

__all__ = [
	"sudokusolver",
	"sudokuresult",
	"InvalidPuzzleError",
	"UnsolvablePuzzleError"
]