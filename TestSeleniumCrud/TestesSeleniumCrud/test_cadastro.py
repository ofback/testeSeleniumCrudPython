import time
import pytest
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service

logging.basicConfig(level=logging.INFO)

# ❗ Caminho do driver que você instalou manualmente:
EDGE_DRIVER_PATH = "/usr/local/bin/msedgedriver"


@pytest.fixture(scope="module")
def driver():

    options = webdriver.EdgeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # ✔ Usando o driver manual, sem webdriver-manager
    service = Service(EDGE_DRIVER_PATH, log_level=logging.INFO)

    try:
        driver = webdriver.Edge(service=service, options=options)
    except Exception as e:
        logging.error(f"Falha ao iniciar o Microsoft Edge Driver: {e}")
        pytest.fail(f"WebDriver Edge não pôde ser iniciado. Erro: {e}")

    driver.maximize_window()
    yield driver
    driver.quit()


@pytest.fixture(autouse=True)
def abrir_pagina(driver):
    driver.get("http://localhost:8080")
    time.sleep(1.5)


wait_time = 10


def test_cadastro_sucesso(driver):
    wait = WebDriverWait(driver, wait_time)

    driver.find_element(By.ID, "telefone").send_keys("(11) 98765-4321")
    driver.find_element(By.ID, "cpf").send_keys("123.456.789-10")
    driver.find_element(By.ID, "email").send_keys("teste@teste.com")
    driver.find_element(By.ID, "senha").send_keys("Senha123@")
    driver.find_element(By.ID, "confirmacaoSenha").send_keys("Senha123@")

    driver.find_element(By.ID, "submitBtn").click()

    success = wait.until(EC.visibility_of_element_located((By.ID, "successMessage")))

    assert "✓" in success.text


def test_senhas_nao_conferem(driver):
    wait = WebDriverWait(driver, wait_time)

    driver.find_element(By.ID, "telefone").send_keys("(11) 98765-4321")
    driver.find_element(By.ID, "cpf").send_keys("123.456.789-10")
    driver.find_element(By.ID, "email").send_keys("teste@teste.com")
    driver.find_element(By.ID, "senha").send_keys("Senha123@")
    driver.find_element(By.ID, "confirmacaoSenha").send_keys("XYZ12345")

    driver.find_element(By.ID, "submitBtn").click()

    erro = wait.until(EC.visibility_of_element_located((By.ID, "confirmacaoSenhaError")))

    assert erro.text == "As senhas não coincidem"


def test_cpf_invalido(driver):
    wait = WebDriverWait(driver, wait_time)

    driver.find_element(By.ID, "telefone").send_keys("(11) 98765-4321")
    driver.find_element(By.ID, "cpf").send_keys("123")
    driver.find_element(By.ID, "email").send_keys("teste@teste.com")
    driver.find_element(By.ID, "senha").send_keys("Senha123@")
    driver.find_element(By.ID, "confirmacaoSenha").send_keys("Senha123@")

    driver.find_element(By.ID, "submitBtn").click()

    erroCpf = wait.until(EC.visibility_of_element_located((By.ID, "cpfError")))

    assert erroCpf.text == "CPF deve estar no formato XXX.XXX.XXX-XX"


def test_email_invalido(driver):
    wait = WebDriverWait(driver, wait_time)

    driver.find_element(By.ID, "telefone").send_keys("(11) 98765-4321")
    driver.find_element(By.ID, "cpf").send_keys("123.456.789-10")
    driver.find_element(By.ID, "email").send_keys("emailerrado")
    driver.find_element(By.ID, "senha").send_keys("Senha123@")
    driver.find_element(By.ID, "confirmacaoSenha").send_keys("Senha123@")

    driver.find_element(By.ID, "submitBtn").click()

    erroEmail = wait.until(EC.visibility_of_element_located((By.ID, "emailError")))

    assert erroEmail.text == "Email deve ser válido"


def test_telefone_invalido(driver):
    wait = WebDriverWait(driver, wait_time)

    driver.find_element(By.ID, "telefone").send_keys("123456")
    driver.find_element(By.ID, "cpf").send_keys("123.456.789-10")
    driver.find_element(By.ID, "email").send_keys("teste@teste.com")
    driver.find_element(By.ID, "senha").send_keys("Senha123@")
    driver.find_element(By.ID, "confirmacaoSenha").send_keys("Senha123@")

    driver.find_element(By.ID, "submitBtn").click()

    erroTelefone = wait.until(EC.visibility_of_element_located((By.ID, "telefoneError")))

    assert erroTelefone.text == "Telefone deve estar no formato (XX) XXXXX-XXXX"
