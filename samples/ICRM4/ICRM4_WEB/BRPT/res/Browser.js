// Procedures globales du projet
//# sourceMappingURL=data:application/json;base64,eyJ2ZXJzaW9uIjozLCJ4X3Bjc29mdF9ub21fbG9naXF1ZSI6IkJyb3dzZXIiLCJ4X3Bjc29mdF90eXBlX2xvZ2lxdWUiOiI2NTUzOSIsInhfcGNzb2Z0X2lkX2Vuc2VtYmxlIjoiNTc2MTgyNDgxMzcyMzIyMTg3NCIsIm1hcHBpbmdzIjoiQSJ9
var Mensagem2eTipos=new NSPCS.NSTypes.CDescriptionEnumeration([{m_sNom:"Sucesso",m_oValeur:1},{m_sNom:"Informativo",m_oValeur:2},{m_sNom:"Alerta",m_oValeur:3},{m_sNom:"Erro",m_oValeur:4}],"Mensagem.Tipos");var Mensagem2eOpcoes=new NSPCS.NSTypes.CDescriptionCombinaison([{m_sNom:"Sucesso",m_oValeur:1},{m_sNom:"Informativo",m_oValeur:2},{m_sNom:"Alerta",m_oValeur:3},{m_sNom:"Erro",m_oValeur:4},{m_sNom:"Alerta_Erro",m_tabNoms:["Erro","Alerta"]},{m_sNom:"Sucesso_Informativo",m_tabNoms:["Informativo","Sucesso"]},{m_sNom:"Todas",m_tabNoms:["Alerta_Erro","Sucesso_Informativo"]}],"Mensagem.Opcoes");
function BROWSER_LOD(event){var __VARS0=new NSPCS.NSValues.CVariablesLocales(0,1);try{clWDUtil.Try();{void 0;}}catch(_E){clWDUtil.xbCatchThrow(_E,event);return;}finally{clWDUtil&&clWDUtil.oFinally();}}BROWSER_LOD[NSPCS.ms_oSymbolDepuisWLEnV2]=true;
function BROWSER_EXIBIRMENSAGEM(V$conteudo){var __VARS0=new NSPCS.NSValues.CVariablesLocales(1,0);__VARS0.xDeclareParametre(NSPCS.NSTypes.oGetDescriptionDINO(0,16).m_oDescriptionStatique,true,V$conteudo);try{clWDUtil.Try();__VARS0.xVerifieParametres(arguments.length);{if(NSPCS.NSOperations.oUnaire(0,BROWSER_VALIDARCONTEUDOMENSAGEM(__VARS0.oGetVariable(0)))){clWDUtil.Renvoyer(false);return;}var V2168583015448=NSPCS.NSValues.oAny2RValue(NSPCS.NSOperations.EnumerationDepuisValeur(Mensagem2eTipos,__VARS0.oGetVariable(0).viGetMembre2("tipo","TIPO",0,0)));if(NSPCS.NSOperations.bComparaison(V2168583015448,Mensagem2eTipos.xiCreeSelonNom("Sucesso"),true,false,false,false)){NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_SUCESSO")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("titulo","TITULO",0,0)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("corpo","CORPO",0,0)));}else if(NSPCS.NSOperations.bComparaison(V2168583015448,Mensagem2eTipos.xiCreeSelonNom("Informativo"),true,false,false,false)){NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_INFO")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("titulo","TITULO",0,0)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("corpo","CORPO",0,0)));}else if(NSPCS.NSOperations.bComparaison(V2168583015448,Mensagem2eTipos.xiCreeSelonNom("Alerta"),true,false,false,false)){NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_WARNING")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("titulo","TITULO",0,0)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("corpo","CORPO",0,0)));}else if(NSPCS.NSOperations.bComparaison(V2168583015448,Mensagem2eTipos.xiCreeSelonNom("Erro"),true,false,false,false)){NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_ERROR")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("titulo","TITULO",0,0)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("corpo","CORPO",0,0)));}else{clWDUtil.Renvoyer(false);return;}clWDUtil.Renvoyer(true);return;void 0;}}catch(_E){clWDUtil.xbCatchThrow(_E);return;}finally{return clWDUtil&&clWDUtil.oFinally([NSPCS.NSTypes.iGetDescription(1)]);}}BROWSER_EXIBIRMENSAGEM[NSPCS.ms_oSymbolDepuisWLEnV2]=true;
function BROWSER_EXIBIRDIALOGO(V$Conteudo,V$acao,V$execNaMaster,V$Parametro){var __VARS0=new NSPCS.NSValues.CVariablesLocales(4,0);__VARS0.xDeclareParametre(NSPCS.NSTypes.oGetDescriptionDINO(0,16).m_oDescriptionStatique,true,V$Conteudo);__VARS0.xDeclareParametre(NSPCS.NSTypes.iGetDescription(16),true,V$acao);__VARS0.xDeclareParametre(NSPCS.NSTypes.iGetDescription(1),true,V$execNaMaster,function(){return false;});__VARS0.xDeclareParametre(NSPCS.NSTypes.iGetDescription(16),false,V$Parametro,function(){return "";});try{clWDUtil.Try();__VARS0.xVerifieParametres(arguments.length);{NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_YESNO")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("titulo","TITULO",0,0)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("corpo","CORPO",0,0)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(1)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(2)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(3)));void 0;}}catch(_E){clWDUtil.xbCatchThrow(_E);return;}finally{clWDUtil&&clWDUtil.oFinally();}}BROWSER_EXIBIRDIALOGO[NSPCS.ms_oSymbolDepuisWLEnV2]=true;
function BROWSER_EXECUTAR(V$pagina,V$Acao,V$mensagensHabilitadas,V$parametros){var __VARS0=new NSPCS.NSValues.CVariablesLocales(4,0);__VARS0.xDeclareParametre(NSPCS.NSTypes.iGetDescription(16),true,V$pagina);__VARS0.xDeclareParametre(NSPCS.NSTypes.iGetDescription(16),true,V$Acao);__VARS0.xDeclareParametre(Mensagem2eOpcoes,true,V$mensagensHabilitadas,function(){return NSPCS.NSValues.oAny2RValue(Mensagem2eOpcoes.xiCreeSelonNom("Todas"));});__VARS0.xDeclareParametre(NSPCS.NSTypes.iGetDescription(16),true,V$parametros,function(){return "";});try{clWDUtil.Try();__VARS0.xVerifieParametres(arguments.length);{__VARS0.DeclareVariable(4,NSPCS.NSTypes.iGetDescription(16));if(NSPCS.NSOperations.bComparaison(__VARS0.iGetPropriete(26,arguments),4,false,true,false,false)){__VARS0.oGetVariable(4).vSetValeur(clWDAJAXMain.AJAXExecuteSynchrone20(NSPCS.NSValues.oAny2Natif(NSPCS.NSOperations.oBinaire(0,NSPCS.NSOperations.oBinaire(0,__VARS0.oGetVariable(0),"."),__VARS0.oGetVariable(1))),"",5,NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(3))),0,{});}else{__VARS0.oGetVariable(4).vSetValeur(clWDAJAXMain.AJAXExecuteSynchrone20(NSPCS.NSValues.oAny2Natif(NSPCS.NSOperations.oBinaire(0,NSPCS.NSOperations.oBinaire(0,__VARS0.oGetVariable(0),"."),__VARS0.oGetVariable(1))),"",5),0,{});}if(NSPCS.NSOperations.bComparaison(NSPCS.NSOperations.Taille(__VARS0.oGetVariable(4)),0,true,false,false,false)){clWDUtil.Renvoyer(NSPCS.NSValues.oAny2RValue(__VARS0.oGetVariable(4)));return;}__VARS0.DeclareVariable(5,NSPCS.NSTypes.oGetDescriptionDINO(0,16).m_oDescriptionStatique,NSPCS.NSOperations.ChaineVersJSON(__VARS0.oGetVariable(4)),0);__VARS0.DeclareVariable(6,Mensagem2eOpcoes,NSPCS.NSOperations.CombinaisonDepuisValeur(Mensagem2eOpcoes,__VARS0.oGetVariable(5).viGetMembre2("tipo","TIPO",0,0)),0);if(NSPCS.NSUtil.bGetBooleen(__VARS0.oGetVariable(2).viGetSousElement(0,[__VARS0.oGetVariable(6)]))){BROWSER_EXIBIRMENSAGEM(__VARS0.oGetVariable(5));}clWDUtil.Renvoyer(NSPCS.NSValues.oAny2RValue(__VARS0.oGetVariable(4)));return;void 0;}}catch(_E){var _bE=true;clWDUtil.xbCatchThrow(_E);return;}finally{try{if(!_bE){ScrollTop();}}catch(_E){clWDUtil.xbCatchThrow(_E);return;}finally{return clWDUtil&&clWDUtil.oFinally([NSPCS.NSTypes.iGetDescription(16)]);}}}BROWSER_EXECUTAR[NSPCS.ms_oSymbolDepuisWLEnV2]=true;
function BROWSER_VALIDARCONTEUDOMENSAGEM(V$Conteudo){var __VARS0=new NSPCS.NSValues.CVariablesLocales(1,0);__VARS0.xDeclareParametre(NSPCS.NSTypes.oGetDescriptionDINO(0,16).m_oDescriptionStatique,true,V$Conteudo);try{clWDUtil.Try();__VARS0.xVerifieParametres(arguments.length);{__VARS0.oGetVariable(0).vSetValeur(__VARS0.oGetVariable(0),0,{});clWDUtil.Renvoyer(true);return;void 0;}}catch(_E){clWDUtil.xbCatchThrow(_E);return;}finally{return clWDUtil&&clWDUtil.oFinally([NSPCS.NSTypes.iGetDescription(1)]);}}BROWSER_VALIDARCONTEUDOMENSAGEM[NSPCS.ms_oSymbolDepuisWLEnV2]=true;
function BROWSER_DEFINIRETIQUETAPAGINAATUAL(V$pagina){var __VARS0=new NSPCS.NSValues.CVariablesLocales(1,0);__VARS0.xDeclareParametre(NSPCS.NSTypes.iGetDescription(16),true,V$pagina);try{clWDUtil.Try();__VARS0.xVerifieParametres(arguments.length);{NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("PaginaCorrente")(__VARS0.oGetVariable(0));void 0;}}catch(_E){clWDUtil.xbCatchThrow(_E);return;}finally{clWDUtil&&clWDUtil.oFinally();}}BROWSER_DEFINIRETIQUETAPAGINAATUAL[NSPCS.ms_oSymbolDepuisWLEnV2]=true;
function BROWSER_EXIBIRMENSAGEMOBJ(V$Conteudo){var __VARS0=new NSPCS.NSValues.CVariablesLocales(1,0);__VARS0.xDeclareParametre(Mensagem.m_oDescriptionDynamique,true,V$Conteudo);try{clWDUtil.Try();__VARS0.xVerifieParametres(arguments.length);{var V2168583021000=NSPCS.NSValues.oAny2RValue(NSPCS.NSOperations.EnumerationDepuisValeur(Mensagem2eTipos,__VARS0.oGetVariable(0).viGetMembre2("Tipo","TIPO",0,4)));if(NSPCS.NSOperations.bComparaison(V2168583021000,Mensagem2eTipos.xiCreeSelonNom("Sucesso"),true,false,false,false)){NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_SUCESSO")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("Titulo","TITULO",0,4)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("Corpo","CORPO",0,4)));}else if(NSPCS.NSOperations.bComparaison(V2168583021000,Mensagem2eTipos.xiCreeSelonNom("Informativo"),true,false,false,false)){NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_INFO")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("Titulo","TITULO",0,4)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("Corpo","CORPO",0,4)));}else if(NSPCS.NSOperations.bComparaison(V2168583021000,Mensagem2eTipos.xiCreeSelonNom("Alerta"),true,false,false,false)){NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_WARNING")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("Titulo","TITULO",0,4)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("Corpo","CORPO",0,4)));}else if(NSPCS.NSOperations.bComparaison(V2168583021000,Mensagem2eTipos.xiCreeSelonNom("Erro"),true,false,false,false)){NSPCS.NSChamps.oGetPage("PAGE_MASTER").viGetProcedure("MSG_ERROR")(NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("Titulo","TITULO",0,4)),NSPCS.NSValues.oAny2Natif(__VARS0.oGetVariable(0).viGetMembre2("Corpo","CORPO",0,4)));}else{clWDUtil.Renvoyer(false);return;}clWDUtil.Renvoyer(true);return;void 0;}}catch(_E){clWDUtil.xbCatchThrow(_E);return;}finally{return clWDUtil&&clWDUtil.oFinally();}}BROWSER_EXIBIRMENSAGEMOBJ[NSPCS.ms_oSymbolDepuisWLEnV2]=true;
function posicionarScrollbar(elemento, posicao, tamanhoLinha = 31, delay = 500){
	scrollbar = document.querySelector(`#tzd${elemento} > div`);
	if (scrollbar) {
		setTimeout(() => scrollbar.scrollTop = tamanhoLinha * (posicao - 1), delay);
		return true;
	}
	return false;
}
function ExibirCriticasElementos(dados) {
	const criticas = JSON.parse(dados).criticas
	
	function obterElemento(identificador) {
		var elemento = document.getElementsByClassName(identificador)
		return elemento[elemento.length - 1]
	}
	
	function obterElementos(identificadores) {
		var elementos = []
		for (let identificador in identificadores) {
			elementos.add(obterElemento(identificador))
		}
		
		return elementos
	}
	
	function formatarElemento(elemento) {
		elemento.classList.add('critica')
	}
	
	function formatarTodosPorIdentificador(identificadores) {
		identificadores.forEach(function (identificador) {
			var campo = obterElemento(identificador)
			formatarElemento(campo)
		})
	}
	
	function limparFormatacaoElemento(elemento) {
		if (elemento.classList){
			if (elemento.classList.contains('critica')) {
				elemento.classList.remove('critica')
			}
		}
	}
	
	function limparFormatacaoDeTodosPorIdentificador(identificadores) {
		identificadores.forEach(function (identificador) {
			var campo = obterElemento(identificador)
			limparFormatacaoElemento(campo)
		})
	}
	
	function adicionarMensagemErro(elemento, conteudo) {
		var mensagem = document.createElement('div')
		mensagem.style = 'color:#b64645;font-family:Mosse,sans-serif;font-size:11px;position:absolute;'
		mensagem.textContent = conteudo
		elemento.parentNode.insertBefore(mensagem, elemento.nextSibling)
	}
	
	function limparMensagemErro(elemento) {
		if (elemento.nextSibling !== null) {
			elemento.nextSibling.remove()
		}
	}
	
	function criticar(critica){
		var elementoCampoPrincipal = obterElemento(critica.campoPrincipal)
		var elementosCamposVinculados = [...obterElementos(critica.camposVinculaods)]
		limparFormatacaoDeTodosPorIdentificador(critica.camposVinculados)
		limparFormatacaoElemento(elementoCampoPrincipal)
		limparMensagemErro(elementoCampoPrincipal)
		
		if (critica.houveCritica) {
			if (critica.camposVinculados.length > 0) {
				formatarTodosPorIdentificador(critica.camposVinculados)
			}
			else {
				formatarElemento(elementoCampoPrincipal)
			}
			adicionarMensagemErro(elementoCampoPrincipal, critica.mensagem)
		} 
	}
	
	for (let critica of criticas) {
		criticar(critica)
	}
}
function retornarPosicaoX(element){
	const object = document.getElementById(element);
	const rect = object.getBoundingClientRect();
	
	return rect.left;
}
function retornarPosicaoY(element){
	const object = document.getElementById(element);
	const rect = object.getBoundingClientRect();
	return rect.top;
}
function baixarArquivo(url, nomeArquivo) {
	if (!url) {
		return false;
	}
	
	const link = document.createElement('a');
	link.href = url;
	link.download = nomeArquivo || '';
	link.style.display = 'none';
	
	document.body.appendChild(link);
	link.click();
	link.remove();
	
	return true;
}
