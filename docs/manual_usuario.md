# Manual do Usuário

## Neste manual

1. [Apresentação](#apresentacao)
2. [Perfis de usuário](#perfis)
3. [Primeiro acesso](#primeiro-acesso)
4. [Conhecendo a tela](#tela)
5. [Tarefas por perfil](#tarefas)
6. [Mensagens do sistema](#mensagens)
7. [Perguntas frequentes](#faq)
8. [Contato](#contato)

<a id="conteudo"></a>

> **Endereço de acesso do Gabarita IF:** [gabarita-if.spaincentral.cloudapp.azure.com](http://gabarita-if.spaincentral.cloudapp.azure.com/). Para uma instalação local, o endereço padrão é `http://127.0.0.1:8000/`; ele só funciona no computador onde o sistema está instalado.

<a id="apresentacao"></a>

## 1. Apresentação

O Gabarita IF é uma plataforma de estudos para ajudar na preparação para o Exame de Seleção do Instituto Federal do Rio Grande do Norte (IFRN). Ela reúne questões de processos seletivos anteriores e simulados oficiais do IFRN e da Meta IFRN para que você pratique em um só lugar.

Com uma conta, você pode:

- pesquisar questões por disciplina, assunto, ano, fonte, dificuldade e situação;
- responder questões e consultar o gabarito comentado;
- organizar questões em cadernos personalizados;
- realizar provas e simulados on-line ou baixar uma versão em PDF para imprimir;
- acompanhar acertos, erros e estatísticas do seu estudo.

O sistema funciona em navegadores de computador e celular. Os nomes de botões podem aparecer com pequenas diferenças de tamanho conforme a tela.

<a id="perfis"></a>

## 2. Perfis de usuário

A área do estudante fica disponível para qualquer conta autenticada. As ações administrativas dependem das permissões atribuídas à conta.

### Visitante

Pode consultar a página pública de apresentação, criar uma conta, entrar ou solicitar a recuperação de senha. Para responder questões e usar a área do estudante, precisa entrar na conta.

### Estudante

É a conta comum usada por quem estuda. A interface chama essa área de “Área do estudante”. Ela permite praticar questões, responder avaliações, criar cadernos, comentar questões e acompanhar o próprio desempenho.

### Administrador e equipe de gestão

A navegação administrativa aparece para contas superusuárias. A equipe também pode receber permissões individuais do Django para ações específicas. A disponibilidade de criar, consultar, editar ou excluir cada tipo de registro depende das permissões concedidas.

<a id="primeiro-acesso"></a>

## 3. Primeiro acesso

### Endereço do sistema

Abra no navegador o endereço oficial do Gabarita IF: [gabarita-if.spaincentral.cloudapp.azure.com](http://gabarita-if.spaincentral.cloudapp.azure.com/). O endereço `http://127.0.0.1:8000/` é apenas o padrão de uma instalação local.

### Como criar uma conta

1. Na página inicial, clique em **Entrar** ou em **Comece Já!**.
2. Na tela **Entrar**, clique em **Cadastre-se**.
3. Informe seu **E-mail**.
4. Digite uma senha e repita a mesma senha em **Confirmação de senha**.
5. Clique em **Cadastrar**.

O cadastro público pede e-mail, senha e confirmação da senha. Siga os avisos que aparecerem caso a senha não atenda às regras exibidas pelo sistema.

![Tela de cadastro do Gabarita IF, com campos de e-mail e senha.](img/cadastro.png)

Tela real de cadastro. A imagem não contém dados pessoais; os campos estão vazios. Destaques: e-mail, senha, confirmação e botão **Cadastrar**.

### Como entrar na conta

1. Na página inicial, clique em **Entrar**.
2. Digite o e-mail usado no cadastro.
3. Digite sua senha.
4. Clique em **Entrar**.

O acesso é feito com o e-mail, não com um nome de usuário. Depois do login, uma conta de estudo segue para **Meu Painel**. Uma conta superusuária segue para o **Dashboard**.

### Como recuperar a senha

1. Na tela **Entrar**, clique em **Esqueci minha senha**.
2. Informe o e-mail associado à conta.
3. Clique em **Enviar instruções**.
4. Abra a mensagem recebida e use o link para criar uma nova senha. Se não encontrar a mensagem, confira a pasta de spam e aguarde alguns minutos.
5. Digite a nova senha duas vezes e clique em **Salvar nova senha**.
6. Volte ao login e entre com o e-mail e a nova senha.

A tela informa que as instruções foram enviadas se houver uma conta com aquele e-mail. A entrega depende de o serviço de e-mail estar configurado e disponível na instalação. Se o link estiver expirado ou inválido, solicite uma nova mensagem pela tela de recuperação.

### Primeiro acesso depois do cadastro

1. Após o cadastro, aguarde a mensagem **Cadastro realizado com sucesso! Faça login para acessar o sistema.**.
2. Na tela de login, informe o mesmo e-mail e a senha criada.
3. Clique em **Entrar** para abrir **Meu Painel**.
4. Se desejar, abra o menu do avatar e escolha **Perfil** para completar nome e sobrenome. Isso é opcional para usar as ferramentas de estudo.

<a id="tela"></a>

## 4. Conhecendo a tela

### Página pública

A página inicial apresenta o Gabarita IF e tem atalhos para as seções **Início**, **Sobre**, **Funcionalidades** e **Experimente**. O botão **Entrar** abre o acesso à conta.

![Página pública do Gabarita IF com apresentação e botão Comece Já!](img/pagina-inicial.png)

Página pública real. O botão **Comece Já!** leva à tela de login, onde também é possível abrir o cadastro.

### Área do estudante

Depois do login, o botão com três linhas no alto da tela abre ou recolhe a navegação lateral. Nela ficam:

- **Meu Painel**: atalhos para praticar e um resumo do estudo;
- **Questões**: pesquisa, filtros e resolução de questões;
- **Avaliações**: provas e simulados;
- **Cadernos**: listas pessoais de questões;
- **Meu Desempenho**: gráficos e resultados por assunto e avaliação.

O avatar no canto superior abre **Perfil**, **Alterar Senha**, **Página inicial** e **Sair**.

![Meu Painel com atalhos para questões, provas, simulados, desempenho e cadernos.](img/painel-estudante.png)

Meu Painel com conteúdo de exemplo. Os atalhos para **Questões**, **Provas**, **Simulados** e cadernos aparecem antes dos resumos de desempenho.

### Área administrativa

Quando uma conta superusuária entra, o menu apresenta também a seção **Área do admin**. O item **Cadastro** abre links para **Questões**, **Avaliações** e **Textos de Apoio**. O item **Usuários** abre a gestão de contas. A área administrativa também mantém os atalhos da área do estudante.

### Áreas principais

- **Questões:** mostra uma questão por vez, a fonte, o código, a disciplina, os assuntos, a dificuldade e as alternativas.
- **Avaliações:** separa **Provas** e **Simulados**, permite ordenar pelo ano e exibe a situação de realização.
- **Cadernos:** mostra os cadernos criados pela própria conta e o total de assuntos, questões e questões respondidas.
- **Meu Desempenho:** apresenta acertos e erros, resultados por avaliação, percentual por assunto e questões realizadas por dia.
- **Dashboard:** para quem tem acesso de gestão, mostra contagens e atalhos para administrar os registros.

<a id="tarefas"></a>

## 5. Tarefas por perfil

Os passos abaixo usam os rótulos existentes na interface. Se uma opção não aparecer para sua conta, ela pode exigir login ou permissão administrativa.

### 5.1 Conta de estudo (área do estudante)

### Como pesquisar e filtrar questões

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Abra **Questões** no menu lateral.
2. Clique no painel **Filtros** para expandi-lo.
3. Escolha uma ou mais **Disciplinas**. Depois dessa escolha, os **Assuntos** correspondentes ficam disponíveis.
4. Se desejar, escolha **Fontes**, **Anos**, **Dificuldades** ou **Status**. Também é possível informar o código da questão.
5. Clique em **Buscar** para aplicar os critérios.
6. Use **Anterior** e **Próxima** para percorrer os resultados; a tela apresenta uma questão por vez.
7. Para voltar à busca sem critérios, abra os filtros e clique em **Limpar filtros**.

Em **Status**, os critérios disponíveis são **Respondidas**, **Não Respondidas**, **Corretas** e **Incorretas**.

> **Resultado esperado:** a lista mostra questões que correspondem aos filtros escolhidos, com a contagem e os controles de navegação.

> **E se der errado?** Se nenhum item aparecer, remova alguns critérios ou clique em **Limpar filtros**. Assuntos só são carregados depois de selecionar uma disciplina.

![Tela Questões com filtro recolhido e questão fictícia de múltipla escolha.](img/questoes.png)

Tela real de questões com conteúdo de demonstração. O painel **Filtros** fica acima da questão; as alternativas e o botão **Responder** aparecem no cartão.

### Como baixar questões em PDF

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Abra **Questões** e expanda **Filtros**.
2. Selecione pelo menos um **Assunto**.
3. Se necessário, escolha outros critérios e clique em **Buscar**.
4. Clique em **Baixar em PDF**.
5. Abra ou salve o arquivo baixado no navegador.

> **Resultado esperado:** o navegador baixa um PDF com as questões que correspondem aos filtros.

> **E se der errado?** A exportação exige um assunto selecionado. Se não houver questões para os filtros, reduza os critérios e tente novamente.

### Como responder e revisar uma questão

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Na página **Questões**, localize uma questão.
2. Marque o botão de opção ao lado da alternativa escolhida.
3. Se quiser eliminar uma alternativa enquanto pensa, clique no ícone de tesoura daquela opção. Isso é apenas uma ajuda visual.
4. Clique em **Responder**.
5. Leia o retorno de acerto ou erro. Depois da resposta, consulte **Gabarito comentado**; se houver, abra também **Vídeo solução** ou **Comentários**.
6. Para tentar a mesma questão novamente, clique em **Refazer** e escolha outra alternativa.

> **Resultado esperado:** a alternativa correta fica destacada e a tela informa se você acertou. Se disponível, o gabarito comentado e os demais materiais aparecem abaixo das alternativas.

> **E se der errado?** É necessário marcar uma alternativa antes de responder. Se ela já foi respondida, use **Refazer** para liberar uma nova tentativa.

### Como comentar uma questão

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Responda a questão para abrir as abas de revisão.
2. Abra a aba **Comentários**.
3. Digite sua contribuição no campo **Escreva um comentário...**.
4. Clique em **Publicar**.

> **Resultado esperado:** a mensagem **Comentário publicado com sucesso.** confirma a publicação.

> **E se der errado?** O comentário não pode ficar vazio. Se o texto não for aceito, revise-o e tente publicar novamente. Você pode editar ou remover os próprios comentários.

### Como criar um caderno personalizado

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Abra **Cadernos** no menu lateral ou clique em **Criar novo caderno** no Meu Painel.
2. Clique em **Criar caderno** se estiver na lista de cadernos.
3. Na seção **Identificação**, informe o campo obrigatório **Nome**.
4. Em **Filtros gerais**, escolha quais questões incluir: todas, não respondidas, já respondidas, acertadas ou erradas. Se desejar, limite por dificuldade e fonte.
5. Em **Blocos de questões**, escolha a disciplina e, se desejar, um ou mais assuntos. Use os botões **+** e **-** para ajustar a quantidade de questões do bloco.
6. Para misturar conteúdos, clique em **Adicionar bloco de questões** e configure o novo bloco.
7. Escolha uma **Cor da capa** se quiser personalizar a aparência.
8. Confira o **Resumo da lista** e clique em **Salvar**.

> **Resultado esperado:** o caderno é criado e aparece em **Cadernos**. A mensagem confirma a criação e informa o nome escolhido. O total efetivo depende das questões disponíveis para os filtros.

> **E se der errado?** Confira o nome e as seleções do bloco. Se o caderno ficar vazio, pode não haver questões cadastradas para a combinação escolhida; edite os blocos ou adicione questões manualmente.

![Janela Criar caderno com o campo Nome e o início dos filtros gerais.](img/criar-caderno.png)

Janela real de criação do caderno. Preencha o nome e use os filtros para definir quais questões farão parte dele.

### Como adicionar uma questão a um caderno

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Abra **Questões** e localize a questão desejada.
2. Clique em **Adicionar questão a um caderno**.
3. Marque um ou mais cadernos na janela que abrir.
4. Clique em **Salvar** no rodapé da janela.
5. Se ainda não tiver um caderno, clique em **Criar novo caderno** nessa mesma janela, preencha os dados e salve.

> **Resultado esperado:** a mensagem **Caderno atualizado com sucesso!** confirma a alteração. No fluxo de criação pela questão, a mensagem informa que o caderno foi criado e a questão adicionada.

> **E se der errado?** Se aparecer **Selecione um caderno válido.**, selecione um caderno da lista e tente salvar novamente.

### Como abrir, editar ou remover um caderno

**Para:** qualquer conta autenticada; cada pessoa gerencia apenas os próprios cadernos.

#### Passo a passo

1. Abra **Cadernos**.
2. No cartão do caderno, abra o menu de ações e escolha **Detalhar** para ver e responder as questões.
3. Para alterar o nome, cor ou seleção de questões, escolha **Editar** e clique em **Salvar**.
4. Para apagar o caderno, escolha **Remover**.
5. Na confirmação, clique em **Remover** para confirmar ou em **Cancelar** para manter o caderno.

> **Resultado esperado:** ao editar, aparece **Caderno atualizado com sucesso!**. Ao remover, aparece **Caderno removido com sucesso!** e o cartão deixa a lista.

> **E se der errado?** Confirme que está na conta que criou o caderno. Se o caderno não tiver questões, abra-o e use **Adicionar questões**.

### Como realizar uma prova ou um simulado on-line

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Abra **Avaliações** no menu lateral.
2. Escolha a aba **Provas** ou **Simulados**.
3. Localize a avaliação. Use a ordenação por **Ano** para mudar a ordem, se desejar.
4. Clique em **Responder avaliação**. Se já houver uma tentativa concluída, o botão será **Refazer avaliação**.
5. Na janela **Como deseja realizar a avaliação?**, selecione **Prova online**.
6. Clique em **Iniciar prova**.
7. Leia cada questão, marque uma alternativa por questão e acompanhe o cronômetro.
8. Quando terminar, clique em **Responder** para enviar suas respostas.

A avaliação on-line tem limite de quatro horas. Ao zerar o cronômetro, o sistema tenta encerrar a avaliação automaticamente. As respostas são enviadas quando a avaliação é finalizada; não feche nem atualize a página antes de concluir.

> **Resultado esperado:** a tela de resultado mostra quantas questões foram respondidas, quantos acertos e erros houve e o tempo gasto. As alternativas corretas e o feedback ficam disponíveis para revisão.

> **E se der errado?** Se uma resposta estiver faltando, volte à questão e marque uma alternativa antes de enviar. Se a tentativa já terminou, abra **Ver último resultado** ou use **Refazer avaliação**.

![Janela de escolha entre Prova online e Prova impressa.](img/formato-avaliacao.png)

Janela real exibida antes de iniciar uma avaliação. Escolha **Prova online** para responder na plataforma ou **Prova impressa** para baixar o PDF.

### Como baixar uma prova para imprimir

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Abra **Avaliações** e selecione **Provas** ou **Simulados**.
2. Na avaliação desejada, clique em **Responder avaliação** ou **Refazer avaliação**.
3. Na janela de formato, selecione **Prova impressa**.
4. Clique em **Iniciar prova**.
5. Abra o PDF baixado e use a opção de impressão do leitor de PDF, se quiser uma cópia em papel.

> **Resultado esperado:** o navegador baixa o PDF da avaliação para consulta ou impressão.

> **E se der errado?** Verifique a pasta de downloads do navegador e se ele bloqueou a abertura de arquivos. A versão impressa não registra respostas na tentativa on-line.

### Como consultar o resultado e refazer uma avaliação

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Abra **Avaliações** e entre na aba correspondente.
2. Na avaliação já feita, clique em **Ver último resultado** para abrir a tentativa mais recente.
3. Para iniciar outra tentativa, clique em **Refazer avaliação**, escolha o formato e clique em **Iniciar prova**.

> **Resultado esperado:** a página exibe o resumo da tentativa selecionada. Na lista, o sistema mostra a situação da avaliação e oferece o link para o último resultado disponível.

> **E se der errado?** Se o link para resultado não aparecer, verifique se existe uma avaliação on-line concluída. A lista fornece o acesso ao resultado mais recente, não um arquivo com todas as tentativas anteriores.

### Como acompanhar o desempenho de estudo

**Para:** qualquer conta autenticada.

#### Passo a passo

1. Abra **Meu Desempenho** no menu lateral ou consulte o resumo no **Meu Painel**.
2. Confira os totais de questões respondidas, acertos e erros.
3. Na página **Meu Desempenho**, consulte o gráfico **Acertos x erros**.
4. Veja **Desempenho por avaliação** e a tabela **Percentual de acertos por assunto**.
5. Consulte **Questões realizadas por dia** para acompanhar a atividade ao longo do tempo.

> **Resultado esperado:** os gráficos e totais refletem as respostas registradas na conta. Se ainda não houver respostas, a tela informa que o histórico está vazio.

> **E se der errado?** Resolva algumas questões ou conclua uma avaliação e volte à página. Os dados são pessoais e não aparecem antes de haver respostas registradas.

### Como atualizar o perfil ou alterar a senha

**Para:** qualquer conta autenticada.

#### Passo a passo para o perfil

1. Clique no avatar no alto da tela e escolha **Perfil**.
2. Clique em **Editar**.
3. Atualize nome, sobrenome, e-mail ou foto, conforme necessário.
4. Clique em **Salvar**.

#### Passo a passo para a senha

1. Abra o menu do avatar e escolha **Alterar Senha**.
2. Informe a senha atual e digite a nova senha nos campos solicitados.
3. Clique em **Salvar nova senha**.

> **Resultado esperado:** ao atualizar o perfil, aparece **Perfil atualizado!**. Ao alterar a senha, use a nova senha no próximo login.

> **E se der errado?** Confira os campos obrigatórios e as regras de senha. Se esqueceu a senha atual, use **Esqueci minha senha** na tela de login.

### 5.2 Administrador ou equipe com permissões

As telas abaixo ficam no **Dashboard**. Os nomes das permissões são controlados pelo sistema; uma conta sem a permissão necessária não consegue concluir a ação. A navegação administrativa aparece no menu para superusuários.

### Como cadastrar, editar ou remover uma questão

**Para:** conta com as permissões de questão correspondentes ou superusuário.

#### Para cadastrar

1. Abra **Dashboard** e expanda **Cadastro**.
2. Escolha **Questões** e clique em **Criar questão**.
3. Na aba **Dados da Questão**, informe disciplina, assunto, dificuldade, fonte, ano e enunciado.
4. Na aba **Alternativas**, preencha as alternativas e marque a correta.
5. Na aba **Resoluções**, preencha o gabarito comentado e, se houver, o endereço do vídeo de solução.
6. Clique em **Salvar** no rodapé da janela.

#### Para editar ou remover

1. Na lista de **Questões**, use **Buscar questões** se precisar localizar um registro.
2. Na linha da questão, use o ícone de lápis para editar; altere os campos e clique em **Salvar**.
3. Para excluir, use o ícone de lixeira, leia **Confirmar exclusão** e clique em **Remover**. Use **Cancelar** para desistir.

> **Resultado esperado:** a lista é atualizada e mostra uma mensagem de confirmação para criação, atualização ou remoção.

> **E se der errado?** Revise os campos indicados na janela. Confira se a alternativa correta foi marcada e se há uma disciplina selecionada antes de escolher assuntos.

### Como cadastrar, editar ou remover uma avaliação

**Para:** conta com as permissões de avaliação correspondentes ou superusuário.

#### Passo a passo

1. Abra **Dashboard**, expanda **Cadastro** e escolha **Avaliações**.
2. Clique em **Criar avaliação**.
3. Na aba **Dados da Avaliação**, informe os dados pedidos, incluindo tipo, fonte e ano.
4. Abra **Blocos de Questões** e configure os blocos para selecionar questões por disciplina e assunto.
5. Use **Adicionar bloco de questões** para incluir outro conjunto, se necessário.
6. Clique em **Salvar**.
7. Para editar, use o ícone de lápis na linha da avaliação; para remover, use a lixeira e confirme em **Remover**.

> **Resultado esperado:** a avaliação aparece na lista e fica disponível na área do estudante conforme o tipo escolhido. A interface confirma a criação, atualização ou remoção.

> **E se der errado?** Confira os campos obrigatórios e os blocos. Verifique também se há questões cadastradas que correspondam às seleções.

### Como cadastrar, editar ou remover um texto de apoio

**Para:** conta com as permissões de texto de apoio correspondentes ou superusuário.

#### Passo a passo

1. Abra **Dashboard**, expanda **Cadastro** e escolha **Textos de Apoio**.
2. Clique em **Criar texto** e informe o título e o conteúdo.
3. Associe as questões relacionadas, se aplicável, e clique em **Salvar**.
4. Para alterar, use o ícone de lápis na linha correspondente e salve.
5. Para excluir, use a lixeira e confirme em **Remover**.

> **Resultado esperado:** a lista de textos é atualizada e apresenta uma mensagem de confirmação.

> **E se der errado?** Confira os campos marcados e tente salvar novamente. Se não houver um botão de criação ou edição, peça à administração a permissão correspondente.

### Como administrar contas de usuário

**Para:** conta com permissões de usuário correspondentes ou superusuário.

#### Passo a passo

1. Abra **Dashboard** e escolha **Usuários**.
2. Use **Buscar usuários** para localizar pelo nome ou e-mail, se necessário.
3. Clique em **Criar usuário** para cadastrar ou use o ícone de lápis para atualizar nome, sobrenome, e-mail ou avatar.
4. Clique em **Salvar** para concluir a criação ou atualização.
5. Para remover outra conta, use a lixeira e confirme em **Remover**.

> **Resultado esperado:** a tabela de usuários reflete a alteração e mostra uma mensagem de confirmação.

> **E se der errado?** A conta que está conectada não pode ser removida por essa tela. Se a gestão de usuários não aparecer, a conta não tem as permissões necessárias.

**Limite da área administrativa:** o Dashboard do projeto oferece gestão para questões, avaliações, textos de apoio e usuários. Não há, nessa navegação, telas próprias para gerenciar disciplinas ou fontes. A atribuição de permissões é feita pela administração do Django, fora do cadastro comum de usuário.

<a id="mensagens"></a>

## 6. Mensagens do sistema

As mensagens aparecem como avisos na interface, normalmente depois de uma ação. Algumas mensagens de erro de campo são exibidas junto do campo correspondente.

| Mensagem | Significado e orientação |
| --- | --- |
| Cadastro realizado com sucesso! Faça login para acessar o sistema. | Conta criada. Volte à tela de login e entre usando o e-mail e a senha cadastrados. |
| Perfil atualizado! | As alterações no perfil foram salvas. |
| Questão criada com sucesso! / Questão atualizada com sucesso! / Questão removida com sucesso! | A ação administrativa sobre a questão foi concluída. Confira a lista para confirmar o registro. |
| Avaliação criada com sucesso! / Avaliação atualizada com sucesso! / Avaliação removida com sucesso! | A ação sobre a prova ou simulado foi concluída. |
| Caderno atualizado com sucesso! / Caderno removido com sucesso! | O caderno foi alterado ou removido. Ao remover, o cartão deixa a lista. |
| Comentário publicado com sucesso. | O comentário foi publicado na questão. |
| Falha ao criar caderno! Verifique os dados fornecidos. | Revise o nome e os filtros dos blocos. Corrija os campos indicados e tente novamente. |
| Falha ao atualizar caderno! | Confira os dados alterados e tente salvar outra vez. |
| Selecione um caderno válido. | Marque pelo menos um caderno disponível antes de salvar a associação da questão. |
| ⚠️ Esta questão não está mais disponível. | A questão deixou de estar disponível enquanto a tela estava aberta. Atualize a lista e escolha outra. |
| ⚠️ Selecione um ASSUNTO nos filtros para exportar o PDF! | Abra os filtros, selecione um assunto e tente baixar o PDF novamente. |
| Nenhuma questão encontrada com os filtros selecionados. | Não há resultado para a combinação escolhida. Remova alguns filtros e faça uma nova busca. |
| Falha ao criar questão! / Falha ao atualizar questão! / Falha ao criar avaliação! / Falha ao atualizar avaliação! | Confira os campos marcados no formulário. Eles indicam o que precisa ser corrigido antes de salvar. |
| Não é possível remover o usuário logado! | A tela impede que a conta conectada remova a si mesma. Para excluir outra conta, selecione o registro correto. |
| Verifique seu e-mail | Foi exibida a confirmação do pedido de redefinição. Verifique caixa de entrada e spam; se a mensagem não chegar, peça suporte à equipe responsável. |

Em uma janela de confirmação de exclusão, **Cancelar** fecha a confirmação sem apagar o registro; **Remover** confirma a exclusão.

<a id="faq"></a>

## 7. Perguntas frequentes

<details>
  <summary>Não sei qual endereço abrir. Qual é o site?</summary>

Acesse o Gabarita IF pelo endereço [gabarita-if.spaincentral.cloudapp.azure.com](http://gabarita-if.spaincentral.cloudapp.azure.com/). O endereço `http://127.0.0.1:8000/` é somente para quem está executando uma instalação local.

</details>

<details>
  <summary>Posso entrar usando meu nome de usuário?</summary>

Não. O campo de login usa o e-mail cadastrado. Digite o endereço de e-mail completo.

</details>

<details>
  <summary>Não consigo criar a conta. O que devo conferir?</summary>

Confira se digitou um e-mail válido, se repetiu a mesma senha nos dois campos e se a senha atende aos avisos de segurança exibidos.

</details>

<details>
  <summary>Não recebi o e-mail para redefinir a senha. E agora?</summary>

Confira a pasta de spam, aguarde alguns minutos e confirme que usou o e-mail associado à conta. Se não chegar, o serviço de envio pode estar indisponível ou não configurado na instalação; entre em contato pelos canais oficiais.

</details>

<details>
  <summary>Não aparecem questões depois de aplicar os filtros.</summary>

Clique em **Limpar filtros** e tente novamente com menos critérios. Para escolher assuntos, selecione primeiro uma disciplina.

</details>

<details>
  <summary>Posso responder sem marcar uma alternativa?</summary>

Não. Marque uma alternativa e clique em **Responder**. O ícone de tesoura apenas ajuda a eliminar visualmente uma opção; ele não envia a resposta.

</details>

<details>
  <summary>Minha resposta fica salva enquanto faço uma avaliação on-line?</summary>

A avaliação é concluída quando você envia o botão **Responder**. Evite fechar ou atualizar a página durante a resolução. Se o cronômetro chegar a zero, o sistema tenta finalizar automaticamente.

</details>

<details>
  <summary>Como vejo uma avaliação que já fiz?</summary>

Abra **Avaliações** e clique em **Ver último resultado** no cartão correspondente. A tela da lista aponta para o resultado mais recente.

</details>

<details>
  <summary>Uma avaliação impressa aparece nos meus resultados on-line?</summary>

Não. A opção **Prova impressa** baixa um PDF. Para registrar respostas e ver o resultado na plataforma, escolha **Prova online**.

</details>

<details>
  <summary>Sou professor. Por que não vejo ferramentas de professor?</summary>

O projeto não implementa um perfil de professor separado. A área do estudante é a mesma para contas autenticadas. As telas administrativas dependem de permissões concedidas pela administração.

</details>

<details>
  <summary>Um botão administrativo não aparece.</summary>

A conta pode não ter a permissão necessária. A solicitação deve ser encaminhada a quem administra o sistema. O menu administrativo aparece para superusuários.

</details>

<details>
  <summary>O que acontece se eu remover um caderno?</summary>

O caderno é removido da sua lista. Antes de confirmar, verifique se selecionou o item correto; use **Cancelar** para manter o caderno.

</details>

<a id="contato"></a>

## 8. Contato

A página pública do projeto apresenta estes canais. Use-os para pedir orientação ou comunicar um problema:

- [WhatsApp do Gabarita IF](https://api.whatsapp.com/send?phone=5584996596574)
- [Instagram @gabaritaif](https://www.instagram.com/gabaritaif/)

Ao pedir ajuda, informe qual página estava usando, o que tentou fazer e a mensagem apresentada. Não envie sua senha. Se anexar uma captura de tela, oculte e-mails, nomes e quaisquer dados pessoais.

Manual preparado a partir da interface e das funcionalidades presentes no Gabarita IF.
