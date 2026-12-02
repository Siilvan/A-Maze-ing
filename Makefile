EXECUTABLE=./a_maze_ing.py
VENV_DIR=./.venv
VENV_PYTHON=$(VENV_DIR)/bin/python3
PYTHON_PATH=$(shell which python3)
BUILD_DIR=./dist
MYPY_FLAGS=--warn-return-any \
		   --warn-unused-ignores \
		   --ignore-missing-imports \
		   --disallow-untyped-defs \
		   --check-untyped-defs

install: build
	@python3 -m venv $(VENV_DIR) 1>/dev/null 2>&1
	@$(VENV_PYTHON) -m pip install -r ./requirements.txt 1>/dev/null 2>&1
	@rm -rf ./maze_generator/build 1>/dev/null 2>&1
	@echo "\033[32mInstall done!\033[0m"

build:
	@echo "\033[34mBuilding...\033[0m"
	@python3 -m pip wheel ./maze_generator/ --no-deps -w $(BUILD_DIR) 1>/dev/null 2>&1
	@echo "\033[34mRemoving artefacts...\033[0m"
	@rm -rf ./maze_generator/build
	@echo "\033[32mBuild done!\033[0m"

_check-install:
	@if [ ! -f "$(VENV_PYTHON)" ]; then \
		echo "\033[31mRun 'make install' first.\033[0m"; \
		exit 1; \
	fi

_install-lint-tools:
	@if ! $(PYTHON_PATH) -c 'import flake8' 1>/dev/null 2>&1; then \
		echo '\033[33mFlake8 is not installed, installing it...\033[0m'; \
		$(PYTHON_PATH) -m pip install flake8 1>/dev/null; \
		echo "\033[32mDone!\033[0m"; \
	fi
	@if ! $(PYTHON_PATH) -c 'import mypy' 1>/dev/null 2>&1; then \
		echo '\033[33mMypy is not installed, installing it...\033[0m'; \
		$(PYTHON_PATH) -m pip install mypy 1>/dev/null; \
		echo "\033[32mDone!\033[0m"; \
	fi

debug: _check-install
	$(VENV_PYTHON) -m pdb $(EXECUTABLE)

run: _check-install
	@if [ ! -n "$(CONF)" ]; then \
		echo "\033[33m"; \
		echo "\nYou did not specify a config;"; \
		echo "The program will run with the default config...\n"; \
		echo "To specify one use 'make run CONF=./maze.conf'\n"; \
		echo "\033[0m"; \
	fi
	@$(VENV_PYTHON) $(EXECUTABLE) $(CONF)

lint: _install-lint-tools
	@echo "\n\033[34m==== Flake 8 ====\033[0m"
	@-$(PYTHON_PATH) -m flake8 . \
		&& echo "\033[32mflake8 outstandingly done!\033[0m";
	@echo "\n\033[34m====  MY PY  ====\033[0m"
	@-$(PYTHON_PATH) -m mypy . $(MYPY_FLAGS) \
		&& echo "\033[32mmypy well done!\033[0m";

lint-strict: _check_install _install-lint-tools
	@echo "\n\033[34m==== Flake 8 ====\033[0m"
	@-$(PYTHON_PATH) -m flake8 . \
		&& echo "\033[32mflake8 outstandingly done!\033[0m";
	@echo "\n\033[34m====  MY PY  ====\033[0m"
	@-$(PYTHON_PATH) -m mypy --strict . \
		&& echo "\033[32mmypy outstandingly done!\033[0m";

clean:
	@pc_count=$$(find . -depth -name "__pycache__" | wc -l); \
	mp_count=$$(find . -depth -name ".mypy_cache" | wc -l); \
	find . -depth -name "__pycache__" -exec rm -rf {} ';'; \
	find . -depth -name ".mypy_cache" -exec rm -rf {} ';'; \
	if [ $$pc_count -gt 0 ]; then \
		echo "\033[32mRemoved $$pc_count __pycache__ directories\033[0m"; \
	fi; \
	if [ $$mp_count -gt 0 ]; then \
		echo "\033[32mRemoved $$mp_count mypy directories\033[0m"; \
	fi;
	@if [ -f "$(VENV_PYTHON)" ]; then \
		yes | $(VENV_PYTHON) -m pip uninstall maze_generator 1>/dev/null; \
		echo "\033[32m\nUninstalled maze_generator.\033[0m"; \
	fi
	@if [ -d $(VENV_DIR) ]; then \
		echo "\033[34mRemoving $(VENV_DIR)...\033[0m"; \
		rm -rf $(VENV_DIR); \
	fi
	@if [ -d $(BUILD_DIR) ]; then \
		echo "\033[34mRemoving $(BUILD_DIR)...\033[0m"; \
		rm -rf $(BUILD_DIR); \
	fi
	@echo "\033[32mDone!\033[0m"

.PHONY: _check_install run install debug
