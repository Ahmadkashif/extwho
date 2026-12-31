module main

import os

fn main() {
	mut total := 0
	for name in os.args {
		total += name.len
	}
	println('letters: ${total}')
}
